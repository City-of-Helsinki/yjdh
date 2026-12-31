import { QueryClient, QueryClientProvider } from '@tanstack/react-query';
import { renderHook } from '@testing-library/react';
import { getAdditionalInfoVerificationRequestKey } from 'kesaseteli-shared/backend-api/backend-api';
import React from 'react';
import useBackendAPI from 'shared/hooks/useBackendAPI';
import useErrorHandler from 'shared/hooks/useErrorHandler';

import useRequestAdditionalInfoVerificationQuery from '../useRequestAdditionalInfoVerificationQuery';

type MutationRenderResult = {
  result: {
    current: ReturnType<typeof useRequestAdditionalInfoVerificationQuery>;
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

  return renderHook(
    () => useRequestAdditionalInfoVerificationQuery(applicationId),
    { wrapper }
  );
};

describe('useRequestAdditionalInfoVerificationQuery', () => {
  const mockPost = jest.fn();
  const mockHandleResponse = jest.fn();
  const mockErrorHandler = jest.fn();

  beforeEach(() => {
    jest.clearAllMocks();
    mockPost.mockResolvedValue({ data: undefined });
    mockHandleResponse.mockImplementation((promise: Promise<void>) => promise);
    (useBackendAPI as jest.Mock).mockReturnValue({
      axios: { post: mockPost },
      handleResponse: mockHandleResponse,
    });
    (useErrorHandler as jest.Mock).mockReturnValue(mockErrorHandler);
  });

  it('posts to the verification request endpoint and handles the response', async () => {
    const applicationId = 'application-456';
    const { result } = renderMutation(applicationId);

    await result.current.mutateAsync();

    expect(mockPost).toHaveBeenCalledWith(
      getAdditionalInfoVerificationRequestKey(applicationId)
    );
    expect(mockHandleResponse).toHaveBeenCalledWith(mockPost.mock.results[0].value);
  });

  it('uses the error handler for mutation errors', async () => {
    const error = new Error('request failed');
    mockPost.mockRejectedValue(error);
    const { result } = renderMutation();

    await expect(result.current.mutateAsync()).rejects.toThrow(error);

    expect(mockErrorHandler).toHaveBeenCalled();
    expect(mockErrorHandler.mock.calls[0][0]).toBe(error);
  });
});
