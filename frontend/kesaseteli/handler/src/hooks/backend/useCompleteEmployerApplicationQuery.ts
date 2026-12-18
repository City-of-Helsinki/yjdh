import {
  useMutation,
  UseMutationOptions,
  UseMutationResult,
  useQueryClient,
} from '@tanstack/react-query';
import EmployerCompleteOperation from 'kesaseteli/handler/types/employer-complete-operation';
import HandlerEmployerApplication from 'kesaseteli/handler/types/HandlerEmployerApplication';
import {
  BackendEndpoint,
  getEmployerApplicationQueryKey,
  getEmployerApplicationTimelineKey,
} from 'kesaseteli-shared/backend-api/backend-api';
import useBackendAPI from 'shared/hooks/useBackendAPI';
import useErrorHandler from 'shared/hooks/useErrorHandler';

const useCompleteEmployerApplicationQuery = (
  id: HandlerEmployerApplication['id'],
  options?: UseMutationOptions<
    HandlerEmployerApplication,
    unknown,
    EmployerCompleteOperation
  >
): UseMutationResult<
  HandlerEmployerApplication,
  unknown,
  EmployerCompleteOperation
> => {
  const { axios, handleResponse } = useBackendAPI();
  const queryClient = useQueryClient();
  const { onSuccess, ...restOptions } = options ?? {};
  return useMutation({
    mutationFn: (operation) => {
      const payload =
        operation.type === 'reject'
          ? { rejection_reason: operation.rejection_reason }
          : undefined;
      return handleResponse<HandlerEmployerApplication>(
        axios.patch(
          `${BackendEndpoint.EMPLOYER_APPLICATIONS}${id}/${operation.type}/`,
          payload
        )
      );
    },
    onSuccess: (data, variables, onMutateResult, context) => {
      void queryClient.invalidateQueries({
        queryKey: [getEmployerApplicationQueryKey(id)],
      });
      void queryClient.invalidateQueries({
        queryKey: [getEmployerApplicationTimelineKey(id)],
      });
      if (onSuccess) {
        void onSuccess(data, variables, onMutateResult, context);
      }
    },
    onError: useErrorHandler(),
    ...restOptions,
  });
};

export default useCompleteEmployerApplicationQuery;
