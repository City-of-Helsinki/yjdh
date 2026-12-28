import { useQuery, UseQueryResult } from '@tanstack/react-query';
import { MessageTemplate } from 'kesaseteli/handler/types/template';
import {
  BackendEndpoint,
  getTemplatesQueryKey,
} from 'kesaseteli-shared/backend-api/backend-api';
import useBackendAPI from 'shared/hooks/useBackendAPI';
import useErrorHandler from 'shared/hooks/useErrorHandler';
import useQuerySideEffect from 'shared/hooks/useQuerySideEffect';
import { DEFAULT_LANGUAGE, SUPPORTED_LANGUAGES } from 'shared/i18n/i18n';

const useMessageTemplatesQuery = (
  targetGroup: string,
  lang?: string
): UseQueryResult<MessageTemplate[]> => {
  const { axios, handleResponse } = useBackendAPI();
  const handleError = useErrorHandler();

  const query = useQuery({
    queryKey: [getTemplatesQueryKey(targetGroup, lang)],
    queryFn: async () => {
      const templates = await handleResponse<MessageTemplate[]>(
        axios.get<MessageTemplate[]>(BackendEndpoint.TEMPLATES, {
          params: {
            ...(lang && { lang }),
            target_group: targetGroup,
          },
        })
      );
      if (
        templates.length === 0 &&
        lang &&
        lang !== DEFAULT_LANGUAGE &&
        (SUPPORTED_LANGUAGES as readonly string[]).includes(lang)
      ) {
        return handleResponse<MessageTemplate[]>(
          axios.get<MessageTemplate[]>(BackendEndpoint.TEMPLATES, {
            params: { lang: DEFAULT_LANGUAGE, target_group: targetGroup },
          })
        );
      }

      return templates;
    },
    enabled: Boolean(targetGroup),
  });

  useQuerySideEffect(query, {
    onError: handleError,
  });

  return query;
};

export default useMessageTemplatesQuery;
