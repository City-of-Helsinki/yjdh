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
  const messagesQuery = useExternalMessagesQuery(applicationId);
  const { data: unreadCountData } =
    useUnreadMessagesCountQuery(applicationId);
  const { mutate: markMessagesRead } =
    useMarkMessagesReadMutation(applicationId);
  const { draft, onDraftChange, isPending, submitMessage } = composer;
  const { refetch } = messagesQuery;
  const [hasVerifiedAccess, setHasVerifiedAccess] = useState(false);
  const [verifiedMessages, setVerifiedMessages] = useState<
    HandlerNote[] | null
  >(null);

  useEffect(() => {
    let isMounted = true;
    setHasVerifiedAccess(false);
    setVerifiedMessages(null);

    void (async () => {
      const result = await refetch();
      if (isMounted) {
        setHasVerifiedAccess(true);
        if (result.isSuccess) {
          setVerifiedMessages(result.data);
        }
      }
    })();

    return () => {
      isMounted = false;
    };
  }, [applicationId, refetch]);

  useEffect(() => {
    if (hasVerifiedAccess && verifiedMessages && unreadCountData?.count) {
      markMessagesRead();
    }
  }, [
    hasVerifiedAccess,
    markMessagesRead,
    unreadCountData?.count,
    verifiedMessages,
  ]);

  if (!hasVerifiedAccess) {
    return null;
  }

  if (!verifiedMessages) {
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
      <EmployerApplicationMessageList messages={verifiedMessages} />
    </section>
  );
};

export default EmployerApplicationCommunicationView;
