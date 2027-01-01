import { QueryClientProvider } from '@tanstack/react-query';
import { renderHook } from '@testing-library/react';
import { EmployerApplicationRejectionReason } from 'kesaseteli/handler/constants/rejection-reasons';
import { BackendEndpoint } from 'kesaseteli-shared/backend-api/backend-api';
import nock from 'nock';
import React from 'react';
import createAxiosTestContext from 'shared/__tests__/utils/create-axios-test-context';
import createReactQueryTestClient from 'shared/__tests__/utils/react-query/create-react-query-test-client';
import BackendAPIProvider from 'shared/backend-api/BackendAPIProvider';
import hdsToast from 'shared/components/toast/Toast';

import finnishTranslations from '../../../../public/locales/fi/common.json';
import useApproverAcceptForPaymentMutation from '../useApproverAcceptForPaymentMutation';
import useApproverRejectMutation from '../useApproverRejectMutation';
import useApproverReturnToHandlerMutation from '../useApproverReturnToHandlerMutation';
import useApproverReturnToReviewMutation from '../useApproverReturnToReviewMutation';

jest.mock('shared/components/toast/Toast', () => ({
  __esModule: true,
  default: jest.fn(),
}));

const mockHdsToast = hdsToast as jest.MockedFunction<typeof hdsToast>;
const API_BASE_TEST_URL = 'https://kesaseteli-api-unit-test.invalid';

describe('approver bulk mutation toasts', () => {
  const axios = createAxiosTestContext(API_BASE_TEST_URL);
  const queryClient = createReactQueryTestClient(axios, API_BASE_TEST_URL);

  const wrapper: React.FC<{ children: React.ReactNode }> = ({ children }) => (
    <BackendAPIProvider baseURL={API_BASE_TEST_URL}>
      <QueryClientProvider client={queryClient}>{children}</QueryClientProvider>
    </BackendAPIProvider>
  );

  beforeAll(() => {
    nock.disableNetConnect();
  });

  afterAll(() => {
    nock.enableNetConnect();
  });

  beforeEach(() => {
    queryClient.clear();
    nock.cleanAll();
    jest.clearAllMocks();
  });

  describe.each([
    {
      name: 'useApproverAcceptForPaymentMutation',
      endpoint: `${BackendEndpoint.EMPLOYER_APPLICATIONS}accept_for_payment/`,
      successLabel: (count: number) =>
        finnishTranslations.applicationList.bulkApproveSuccess.replace(
          '{{count}}',
          String(count)
        ),
      warningLabel: (count: number) =>
        finnishTranslations.applicationList.bulkApproveFailed.replace(
          '{{count}}',
          String(count)
        ),
      execute: async (ids: string[]) => {
        const { result } = renderHook(
          () => useApproverAcceptForPaymentMutation(),
          { wrapper }
        );
        return result.current.mutateAsync(ids);
      },
    },
    {
      name: 'useApproverRejectMutation',
      endpoint: `${BackendEndpoint.EMPLOYER_APPLICATIONS}approver_reject/`,
      successLabel: (count: number) =>
        finnishTranslations.applicationList.bulkRejectSuccess.replace(
          '{{count}}',
          String(count)
        ),
      warningLabel: (count: number) =>
        finnishTranslations.applicationList.bulkRejectFailed.replace(
          '{{count}}',
          String(count)
        ),
      execute: async (ids: string[]) => {
        const { result } = renderHook(() => useApproverRejectMutation(), {
          wrapper,
        });
        return result.current.mutateAsync({
          applicationIds: ids,
          rejectionReason: EmployerApplicationRejectionReason.TAX_DEBT,
        });
      },
    },
    {
      name: 'useApproverReturnToHandlerMutation',
      endpoint: `${BackendEndpoint.EMPLOYER_APPLICATIONS}return_to_handler_queue/`,
      successLabel: (count: number) =>
        finnishTranslations.applicationList.bulkReturnToHandlerSuccess.replace(
          '{{count}}',
          String(count)
        ),
      warningLabel: (count: number) =>
        finnishTranslations.applicationList.bulkReturnToHandlerFailed.replace(
          '{{count}}',
          String(count)
        ),
      execute: async (ids: string[]) => {
        const { result } = renderHook(
          () => useApproverReturnToHandlerMutation(),
          { wrapper }
        );
        return result.current.mutateAsync(ids);
      },
    },
    {
      name: 'useApproverReturnToReviewMutation',
      endpoint: `${BackendEndpoint.EMPLOYER_APPLICATIONS}return_to_payment_review/`,
      successLabel: (count: number) =>
        finnishTranslations.applicationList.bulkReturnToPaymentReviewSuccess.replace(
          '{{count}}',
          String(count)
        ),
      warningLabel: (count: number) =>
        finnishTranslations.applicationList.bulkReturnToPaymentReviewFailed.replace(
          '{{count}}',
          String(count)
        ),
      execute: async (ids: string[]) => {
        const { result } = renderHook(
          () => useApproverReturnToReviewMutation(),
          { wrapper }
        );
        return result.current.mutateAsync(ids);
      },
    },
  ])('$name', ({ endpoint, successLabel, warningLabel, execute }) => {
    it('shows success and alert toasts through hdsToast for partial success', async () => {
      nock(API_BASE_TEST_URL)
        .post(endpoint)
        .reply(200, {
          successful_ids: ['app-1', 'app-2'],
          failed_ids: ['app-3'],
        });

      await execute(['app-1', 'app-2', 'app-3']);

      expect(mockHdsToast).toHaveBeenCalledWith({
        autoDismissTime: 5000,
        type: 'success',
        labelText: successLabel(2),
        text: '',
      });
      expect(mockHdsToast).toHaveBeenCalledWith({
        autoDismissTime: 5000,
        type: 'alert',
        labelText: warningLabel(1),
        text: null,
      });
    });

    it('shows validation error toast on HTTP 400 with application_ids errors', async () => {
      nock(API_BASE_TEST_URL)
        .post(endpoint)
        .reply(400, { application_ids: ['Invalid ID.', 'Duplicate ID.'] });

      await expect(execute(['app-1'])).rejects.toThrow();

      expect(mockHdsToast).toHaveBeenCalledTimes(1);
      expect(mockHdsToast).toHaveBeenCalledWith({
        autoDismissTime: 5000,
        type: 'error',
        labelText: 'Invalid ID. Duplicate ID.',
        text: null,
      });
    });

    it('shows generic error toast on HTTP 500', async () => {
      nock(API_BASE_TEST_URL)
        .post(endpoint)
        .reply(500, { detail: 'Internal server error' });

      await expect(execute(['app-1'])).rejects.toThrow();

      expect(mockHdsToast).toHaveBeenCalledTimes(1);
      expect(mockHdsToast).toHaveBeenCalledWith({
        autoDismissTime: 5000,
        type: 'error',
        labelText: finnishTranslations.error.generic.label,
        text: finnishTranslations.error.generic.text,
      });
    });
  });
});
