import { useMutation, UseMutationResult } from '@tanstack/react-query';
import { getAdditionalInfoVerificationKey } from 'kesaseteli-shared/backend-api/backend-api';
import useBackendAPI from 'shared/hooks/useBackendAPI';

const useVerifyAdditionalInfoQuery = (
  applicationId: string
): UseMutationResult<void, unknown, { code: string }> => {
  const { axios, handleResponse } = useBackendAPI();
  return useMutation({
    mutationFn: ({ code }: { code: string }) =>
      handleResponse<void>(
        axios.post(getAdditionalInfoVerificationKey(applicationId), { code })
      ),
  });
};

export default useVerifyAdditionalInfoQuery;
