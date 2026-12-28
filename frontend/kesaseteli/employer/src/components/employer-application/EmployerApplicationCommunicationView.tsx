import { Notification } from 'hds-react';
import { useTranslation } from 'next-i18next';
import React, { useEffect, useState } from 'react';
import { $Notification } from 'shared/components/notification/Notification.sc';

import useExternalMessagesQuery from '../../hooks/backend/useExternalMessagesQuery';
import useMarkMessagesReadMutation from '../../hooks/backend/useMarkMessagesReadMutation';
import useUnreadMessagesCountQuery from '../../hooks/backend/useUnreadMessagesCountQuery';
import type { EmployerMessageComposer } from '../../hooks/useEmployerMessageComposer';
import type { HandlerNote } from '../../types/note';
import EmployerApplicationMessageList from './EmployerApplicationMessageList';
import EmployerMessageForm from './EmployerMessageForm';

type Props = {
  applicationId: string;
  composer: EmployerMessageComposer;
};

const EmployerApplicationCommunicationView: React.FC<Props> = ({
  applicationId,
  composer,
}) => {
  const { t } = useTranslation();
  const {
    data: queryMessages,
    isError: isMessagesError,
    refetch,
  } = useExternalMessagesQuery(applicationId);
  const { data: unreadCountData } = useUnreadMessagesCountQuery(applicationId);
  const { mutate: markMessagesRead } =
    useMarkMessagesReadMutation(applicationId);
  const { draft, onDraftChange, isPending, submitMessage } = composer;
  const [accessState, setAccessState] = useState<
    'verifying' | 'allowed' | 'denied'
  >('verifying');
  const [initialMessages, setInitialMessages] = useState<HandlerNote[]>([]);

  useEffect(() => {
    let isMounted = true;
    setAccessState('verifying');
    setInitialMessages([]);

    void (async () => {
      const result = await refetch();
      if (!isMounted) return;
      if (result.isSuccess && result.data) {
        setInitialMessages(result.data);
        setAccessState('allowed');
      } else {
        setAccessState('denied');
      }
    })();

    return () => {
      isMounted = false;
    };
  }, [applicationId, refetch]);

  const isAccessAllowed = accessState === 'allowed' && !isMessagesError;
  const messages = queryMessages ?? initialMessages;

  useEffect(() => {
    if (isAccessAllowed && unreadCountData?.count) {
      markMessagesRead();
    }
  }, [isAccessAllowed, markMessagesRead, unreadCountData?.count]);

  if (accessState === 'verifying') {
    return null;
  }

  if (!isAccessAllowed) {
    return (
      <$Notification
        label={t('common:handlerApplication.notFound')}
        type="alert"
      />
    );
  }

  return (
    <section>
      {unreadCountData && unreadCountData.count > 0 && (
        <Notification label={t('common:newMessages.title')} type="info">
          {t('common:newMessages.text')}
        </Notification>
      )}
      <h2>{t('common:handlerApplication.messages')}</h2>
      <EmployerMessageForm
        draft={draft}
        onDraftChange={onDraftChange}
        isPending={isPending}
        onSubmit={submitMessage}
      />
      <EmployerApplicationMessageList messages={messages} />
    </section>
  );
};

export default EmployerApplicationCommunicationView;
