import { useMutation, UseMutationResult } from '@tanstack/react-query';
import { getAdditionalInfoVerificationRequestKey } from 'kesaseteli-shared/backend-api/backend-api';
import useBackendAPI from 'shared/hooks/useBackendAPI';
import useErrorHandler from 'shared/hooks/useErrorHandler';

const useRequestAdditionalInfoVerificationQuery = (
  applicationId: string
): UseMutationResult<void, unknown, void> => {
  const { axios, handleResponse } = useBackendAPI();
  return useMutation({
    mutationFn: () =>
      handleResponse<void>(
        axios.post(getAdditionalInfoVerificationRequestKey(applicationId))
      ),
    onError: useErrorHandler(),
  });
};

export default useRequestAdditionalInfoVerificationQuery;
