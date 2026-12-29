import { useMutation } from '@tanstack/react-query';
import { renderHook } from '@testing-library/react';
import { getAdditionalInfoVerificationKey } from 'kesaseteli-shared/backend-api/backend-api';
import useBackendAPI from 'shared/hooks/useBackendAPI';
import useErrorHandler from 'shared/hooks/useErrorHandler';

import useVerifyAdditionalInfoQuery from '../useVerifyAdditionalInfoQuery';

type MutationConfig = {
  mutationFn: (variables: { code: string }) => Promise<void>;
  onError: (error: unknown) => void;
};

jest.mock('@tanstack/react-query', () => ({
  useMutation: jest.fn(),
}));

jest.mock('shared/hooks/useBackendAPI');
jest.mock('shared/hooks/useErrorHandler');

const getMutationConfig = (
  applicationId = 'application-123'
): MutationConfig =>
  renderHook(() => useVerifyAdditionalInfoQuery(applicationId)).result
    .current as unknown as MutationConfig;

describe('useVerifyAdditionalInfoQuery', () => {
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
    (useMutation as jest.Mock).mockImplementation(
      (config: MutationConfig) => config
    );
  });

  it('posts the verification code to the application endpoint', async () => {
    const applicationId = 'application-456';
    const code = '123456';
    const mutationConfig = getMutationConfig(applicationId);

    await mutationConfig.mutationFn({ code });

    expect(mockPost).toHaveBeenCalledWith(
      getAdditionalInfoVerificationKey(applicationId),
      { code }
    );
    expect(mockHandleResponse).toHaveBeenCalledWith(mockPost.mock.results[0].value);
  });

  it('uses the error handler for mutation errors', () => {
    const mutationConfig = getMutationConfig();
    const error = new Error('verification failed');

    mutationConfig.onError(error);

    expect(mockErrorHandler).toHaveBeenCalledWith(error);
  });
});
