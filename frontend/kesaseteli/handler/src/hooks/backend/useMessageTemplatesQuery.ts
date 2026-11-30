import { useQuery, UseQueryResult } from '@tanstack/react-query';
import { MessageTemplate } from 'kesaseteli/handler/types/template';
import {
  BackendEndpoint,
  getTemplatesQueryKey,
} from 'kesaseteli-shared/backend-api/backend-api';
import useBackendAPI from 'shared/hooks/useBackendAPI';
import useErrorHandler from 'shared/hooks/useErrorHandler';
import useQuerySideEffect from 'shared/hooks/useQuerySideEffect';

const useMessageTemplatesQuery = (
  targetGroup: string,
  lang?: string
): UseQueryResult<MessageTemplate[]> => {
  const { axios, handleResponse } = useBackendAPI();
  const handleError = useErrorHandler();

  const query = useQuery({
    queryKey: [getTemplatesQueryKey(targetGroup, lang)],
    queryFn: () =>
      handleResponse<MessageTemplate[]>(
        axios.get<MessageTemplate[]>(BackendEndpoint.TEMPLATES, {
          params: {
            ...(lang && { lang }),
            target_group: targetGroup,
          },
        })
      ),
    enabled: Boolean(targetGroup),
  });

  useQuerySideEffect(query, {
    onError: handleError,
  });

  return query;
};

export default useMessageTemplatesQuery;
