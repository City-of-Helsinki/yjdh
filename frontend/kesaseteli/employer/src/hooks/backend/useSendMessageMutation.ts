import {
  useMutation,
  UseMutationResult,
  useQueryClient,
} from '@tanstack/react-query';
import { BackendEndpoint } from 'kesaseteli-shared/backend-api/backend-api';
import useBackendAPI from 'shared/hooks/useBackendAPI';
import useErrorHandler from 'shared/hooks/useErrorHandler';

import { HandlerNote } from '../../types/note';

export type SendMessagePayload = {
  content: string;
};

const useSendMessageMutation = (
  applicationId: string
): UseMutationResult<HandlerNote, unknown, SendMessagePayload> => {
  const { axios, handleResponse } = useBackendAPI();
  const queryClient = useQueryClient();
  const errorHandler = useErrorHandler();

  return useMutation({
    mutationFn: ({ content }: SendMessagePayload) =>
      handleResponse<HandlerNote>(
        axios.post(
          `${BackendEndpoint.HANDLER_NOTES}${applicationId}/send-message/`,
          { content }
        )
      ),
    onSuccess: async () => {
      // The status may change to "additional information provided"
      await Promise.all([
        queryClient.invalidateQueries({
          queryKey: [
            BackendEndpoint.HANDLER_NOTES,
            applicationId,
            'external-messages',
          ],
        }),
        queryClient.invalidateQueries({
          queryKey: [
            `${BackendEndpoint.EMPLOYER_APPLICATIONS}${applicationId}/`,
          ],
        }),
      ]);
    },
    onError: errorHandler,
  });
};

export default useSendMessageMutation;
