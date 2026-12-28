import {
  useMutation,
  UseMutationResult,
  useQueryClient,
} from '@tanstack/react-query';
import { isAxiosError } from 'axios';
import { EmployerApplicationRejectionReason } from 'kesaseteli/handler/constants/rejection-reasons';
import { BackendEndpoint } from 'kesaseteli-shared/backend-api/backend-api';
import { useTranslation } from 'next-i18next';
import showErrorToast from 'shared/components/toast/show-error-toast';
import showSuccessToast from 'shared/components/toast/show-success-toast';
import hdsToast from 'shared/components/toast/Toast';
import useBackendAPI from 'shared/hooks/useBackendAPI';

import { ApproverBulkActionResult } from '../../types/application';

export type ApproverRejectPayload = {
  applicationIds: string[];
  rejectionReason: EmployerApplicationRejectionReason;
};

type UseApproverRejectMutationParams = {
  onSuccess?: () => void;
};

const useApproverRejectMutation = (
  params?: UseApproverRejectMutationParams
): UseMutationResult<
  ApproverBulkActionResult,
  Error,
  ApproverRejectPayload
> => {
  const { axios, handleResponse } = useBackendAPI();
  const queryClient = useQueryClient();
  const { t } = useTranslation();

  return useMutation({
    mutationFn: ({ applicationIds, rejectionReason }: ApproverRejectPayload) =>
      handleResponse<ApproverBulkActionResult>(
        axios.post<ApproverBulkActionResult>(
          `${BackendEndpoint.EMPLOYER_APPLICATIONS}approver_reject/`,
          {
            application_ids: applicationIds,
            rejection_reason: rejectionReason,
          }
        )
      ),
    onSuccess: (data) => {
      if (data.successful_ids.length > 0) {
        showSuccessToast(
          t('common:applicationList.bulkRejectSuccess', {
            count: data.successful_ids.length,
          }),
          ''
        );
      }
      if (data.failed_ids.length > 0) {
        hdsToast({
          autoDismissTime: 5000,
          type: 'alert',
          labelText: t('common:applicationList.bulkRejectFailed', {
            count: data.failed_ids.length,
          }),
          text: null,
        });
      }
      params?.onSuccess?.();
    },
    onError: (error) => {
      if (isAxiosError(error) && error.response?.status === 400) {
        const data = error.response.data as
          | { application_ids?: string | string[] }
          | undefined;
        const message = data?.application_ids;
        if (message) {
          showErrorToast(
            Array.isArray(message) ? message.join(' ') : message,
            null
          );
          return;
        }
      }
      showErrorToast(
        t('common:error.generic.label'),
        t('common:error.generic.text')
      );
    },
    onSettled: async () => {
      await queryClient.invalidateQueries({
        queryKey: [BackendEndpoint.EMPLOYER_APPLICATIONS],
      });
    },
  });
};

export default useApproverRejectMutation;
