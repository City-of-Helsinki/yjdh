import {
  useMutation,
  UseMutationResult,
  useQueryClient,
} from '@tanstack/react-query';
import { BackendEndpoint } from 'kesaseteli-shared/backend-api/backend-api';
import useBackendAPI from 'shared/hooks/useBackendAPI';
import useErrorHandler from 'shared/hooks/useErrorHandler';
import { AttachmentType, KesaseteliAttachment } from 'shared/types/attachment';

export type UploadAdditionalAttachmentPayload = {
  file: File;
  attachmentType: AttachmentType;
};

/**
 * Uploads an attachment to an already submitted application's summer voucher.
 * The backend records the upload on the application timeline.
 */
const useUploadAdditionalAttachmentMutation = (
  voucherId: string,
  applicationId: string
): UseMutationResult<
  KesaseteliAttachment,
  unknown,
  UploadAdditionalAttachmentPayload
> => {
  const { axios, handleResponse } = useBackendAPI();
  const queryClient = useQueryClient();
  const errorHandler = useErrorHandler();

  return useMutation({
    mutationFn: ({
      file,
      attachmentType,
    }: UploadAdditionalAttachmentPayload) => {
      const data = new FormData();
      data.append('attachment_type', attachmentType);
      data.append('attachment_file', file);
      return handleResponse<KesaseteliAttachment>(
        axios.post(
          `${BackendEndpoint.EMPLOYER_SUMMER_VOUCHERS}${voucherId}/additional-attachments/`,
          data,
          { headers: { 'Content-type': 'multipart/form-data' } }
        )
      );
    },
    onSuccess: () =>
      queryClient.invalidateQueries({
        queryKey: [`${BackendEndpoint.EMPLOYER_APPLICATIONS}${applicationId}/`],
      }),
    onError: errorHandler,
  });
};

export default useUploadAdditionalAttachmentMutation;
