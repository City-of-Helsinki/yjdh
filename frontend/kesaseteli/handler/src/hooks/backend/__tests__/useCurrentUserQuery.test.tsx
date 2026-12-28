import { QueryClientProvider } from '@tanstack/react-query';
import { act, renderHook, waitFor } from '@testing-library/react';
import { BackendEndpoint } from 'kesaseteli-shared/backend-api/backend-api';
import nock from 'nock';
import React from 'react';
import createAxiosTestContext from 'shared/__tests__/utils/create-axios-test-context';
import createReactQueryTestClient from 'shared/__tests__/utils/react-query/create-react-query-test-client';
import BackendAPIProvider from 'shared/backend-api/BackendAPIProvider';

import useCurrentUserQuery from '../useCurrentUserQuery';

const API_BASE_TEST_URL = 'https://kesaseteli-api-unit-test.invalid';

describe('useCurrentUserQuery', () => {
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
  });

  it('does not refetch on mount after a 500 error, while still allowing explicit refetch', async () => {
    let requestCount = 0;

    nock(API_BASE_TEST_URL)
      .get(BackendEndpoint.CURRENT_USER)
      .times(2)
      .reply(500, () => {
        requestCount += 1;
        return { detail: 'Internal server error' };
      });

    const firstObserver = renderHook(
      () => useCurrentUserQuery({ enabled: true }),
      { wrapper }
    );

    await waitFor(() => {
      expect(firstObserver.result.current.isError).toBe(true);
    });
    expect(requestCount).toBe(1);

    const secondObserver = renderHook(
      () => useCurrentUserQuery({ enabled: true }),
      { wrapper }
    );

    expect(secondObserver.result.current.isError).toBe(true);
    expect(secondObserver.result.current.isLoading).toBe(false);
    expect(requestCount).toBe(1);

    await act(async () => {
      await secondObserver.result.current.refetch();
    });
    expect(requestCount).toBe(2);
  });
});
