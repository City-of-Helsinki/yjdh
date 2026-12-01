import { ButtonSize } from 'hds-react';
import { useTranslation } from 'next-i18next';
import React, { useState } from 'react';
import Button from 'shared/components/button/Button';
import useLocale from 'shared/hooks/useLocale';

import useSendMessageMutation from '../../hooks/backend/useSendMessageMutation';
import {
  $CharCounter,
  $FormActions,
  $FormContainer,
  $Instructions,
  $TextArea,
  $Toolbar,
} from './EmployerMessageForm.sc';

export const MESSAGE_MAX_CHARS = 4096;
const CHAR_COUNTER_WARN_THRESHOLD = 100;

type Props = {
  applicationId: string;
};

const EmployerMessageForm: React.FC<Props> = ({ applicationId }) => {
  const { t } = useTranslation();
  const locale = useLocale();
  const [content, setContent] = useState('');
  const { mutate: sendMessage, isPending } =
    useSendMessageMutation(applicationId);

  const handleSubmit = (event: React.FormEvent): void => {
    event.preventDefault();
    if (!content.trim() || isPending) return;
    sendMessage(
      { content: content.trim() },
      {
        onSuccess: () => {
          setContent('');
        },
      }
    );
  };

  const charsLeft = MESSAGE_MAX_CHARS - content.length;

  return (
    <$FormContainer
      onSubmit={handleSubmit}
      noValidate
      aria-label={t('common:employerMessages.title')}
    >
      <$Instructions>
        <h3>{t('common:employerMessages.title')}</h3>
        <p>{t('common:employerMessages.instructions')}</p>
      </$Instructions>
      <$TextArea
        id="employer-message-content"
        label={t('common:employerMessages.contentLabel')}
        value={content}
        onChange={(e) => setContent(e.target.value)}
        maxLength={MESSAGE_MAX_CHARS}
        required
        rows={4}
      />
      <$CharCounter $isNearLimit={charsLeft <= CHAR_COUNTER_WARN_THRESHOLD}>
        {`${charsLeft.toLocaleString(
          locale
        )} / ${MESSAGE_MAX_CHARS.toLocaleString(locale)}`}
      </$CharCounter>
      <$Toolbar>
        <$FormActions>
          <Button
            type="submit"
            size={ButtonSize.Small}
            disabled={!content.trim() || isPending}
            isLoading={isPending}
            loadingText={t('common:employerMessages.sending')}
          >
            {t('common:employerMessages.send')}
          </Button>
        </$FormActions>
      </$Toolbar>
    </$FormContainer>
  );
};

export default EmployerMessageForm;
