import { useMutation } from '@tanstack/react-query';
import { renderHook } from '@testing-library/react';
import { getAdditionalInfoVerificationRequestKey } from 'kesaseteli-shared/backend-api/backend-api';
import useBackendAPI from 'shared/hooks/useBackendAPI';
import useErrorHandler from 'shared/hooks/useErrorHandler';

import useRequestAdditionalInfoVerificationQuery from '../useRequestAdditionalInfoVerificationQuery';

type MutationConfig = {
  mutationFn: () => Promise<void>;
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
  renderHook(() =>
    useRequestAdditionalInfoVerificationQuery(applicationId)
  ).result.current as unknown as MutationConfig;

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
    (useMutation as jest.Mock).mockImplementation(
      (config: MutationConfig) => config
    );
  });

  it('posts to the verification request endpoint and handles the response', async () => {
    const applicationId = 'application-456';
    const mutationConfig = getMutationConfig(applicationId);

    await mutationConfig.mutationFn();

    expect(mockPost).toHaveBeenCalledWith(
      getAdditionalInfoVerificationRequestKey(applicationId)
    );
    expect(mockHandleResponse).toHaveBeenCalledWith(mockPost.mock.results[0].value);
  });

  it('uses the error handler for mutation errors', () => {
    const mutationConfig = getMutationConfig();
    const error = new Error('request failed');

    mutationConfig.onError(error);

    expect(mockErrorHandler).toHaveBeenCalledWith(error);
  });
});
