import { QueryClient, QueryClientProvider } from '@tanstack/react-query';
import { renderHook } from '@testing-library/react';
import { getAdditionalInfoVerificationKey } from 'kesaseteli-shared/backend-api/backend-api';
import React from 'react';
import useBackendAPI from 'shared/hooks/useBackendAPI';
import useErrorHandler from 'shared/hooks/useErrorHandler';

import useVerifyAdditionalInfoQuery from '../useVerifyAdditionalInfoQuery';

type MutationRenderResult = {
  result: {
    current: ReturnType<typeof useVerifyAdditionalInfoQuery>;
  };
};

jest.mock('shared/hooks/useBackendAPI');
jest.mock('shared/hooks/useErrorHandler');

const renderMutation = (
  applicationId = 'application-123'
): MutationRenderResult => {
  const queryClient = new QueryClient({
    defaultOptions: { mutations: { retry: false } },
  });
  const wrapper: React.FC<{ children: React.ReactNode }> = ({ children }) =>
    React.createElement(QueryClientProvider, { client: queryClient }, children);

  return renderHook(() => useVerifyAdditionalInfoQuery(applicationId), {
    wrapper,
  });
};

describe('useVerifyAdditionalInfoQuery', () => {
  const mockPost = jest.fn();
  const mockHandleResponse = jest.fn();

  beforeEach(() => {
    jest.clearAllMocks();
    mockPost.mockResolvedValue({ data: undefined });
    mockHandleResponse.mockImplementation((promise: Promise<void>) => promise);
    (useBackendAPI as jest.Mock).mockReturnValue({
      axios: { post: mockPost },
      handleResponse: mockHandleResponse,
    });
  });

  it('posts the verification code to the application endpoint', async () => {
    const applicationId = 'application-456';
    const code = '123456';
    const { result } = renderMutation(applicationId);

    await result.current.mutateAsync({ code });

    expect(mockPost).toHaveBeenCalledWith(
      getAdditionalInfoVerificationKey(applicationId),
      { code }
    );
    expect(mockHandleResponse).toHaveBeenCalledWith(
      mockPost.mock.results[0].value
    );
  });

  it('does not configure a second mutation-level error handler', async () => {
    const error = new Error('verification failed');
    mockPost.mockRejectedValue(error);
    const { result } = renderMutation();

    await expect(result.current.mutateAsync({ code: '123456' })).rejects.toThrow(
      error
    );

    expect(useErrorHandler).not.toHaveBeenCalled();
  });
});
