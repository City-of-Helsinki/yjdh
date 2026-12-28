import { ButtonSize, IconPlus, RadioButton } from 'hds-react';
import { useTranslation } from 'next-i18next';
import React, { useRef, useState } from 'react';
import Button from 'shared/components/button/Button';
import showErrorToast from 'shared/components/toast/show-error-toast';
import showSuccessToast from 'shared/components/toast/show-success-toast';
import {
  ATTACHMENT_CONTENT_TYPES,
  ATTACHMENT_MAX_SIZE,
  ATTACHMENT_TYPES,
} from 'shared/constants/attachment-constants';
import type { AttachmentType } from 'shared/types/attachment';
import { convertToUIDateAndTimeFormat } from 'shared/utils/date.utils';

import useOpenAttachment from '../../hooks/backend/useOpenAttachment';
import useUploadAdditionalAttachmentMutation from '../../hooks/backend/useUploadAdditionalAttachmentMutation';
import type { HandlerAttachment } from '../../types/HandlerEmployerApplication';
import {
  $AttachmentList,
  $FormContainer,
  $HiddenFileInput,
  $Instructions,
  $TypeGroup,
} from './EmployerMessageForm.sc';

const TITLE_KEY = 'common:employerAttachments.title';

type EmployerAttachmentFormProps = {
  voucherId: string;
  applicationId: string;
  attachments: HandlerAttachment[];
};

type AttachmentListProps = {
  attachments: HandlerAttachment[];
  onOpenAttachment: (attachment: HandlerAttachment) => Promise<void>;
};

const EmployerAttachmentList: React.FC<AttachmentListProps> = ({
  attachments,
  onOpenAttachment,
}) => {
  const { t } = useTranslation();

  return (
    <$AttachmentList
      aria-label={t('common:handlerApplication.attachmentsTitle')}
    >
      {attachments.map((attachment) => (
        <li key={attachment.id}>
          <button
            type="button"
            className="attachment-link"
            onClick={() => onOpenAttachment(attachment)}
          >
            {attachment.attachment_file_name}
          </button>
          <span>
            {t(`common:employerAttachments.${attachment.attachment_type}`)}
            {attachment.created_at
              ? `, ${convertToUIDateAndTimeFormat(attachment.created_at)}`
              : ''}
          </span>
        </li>
      ))}
    </$AttachmentList>
  );
};

const EmployerAttachmentForm: React.FC<EmployerAttachmentFormProps> = ({
  voucherId,
  applicationId,
  attachments,
}) => {
  const { t } = useTranslation();
  const fileInputRef = useRef<HTMLInputElement>(null);
  const [attachmentType, setAttachmentType] = useState<AttachmentType>(
    ATTACHMENT_TYPES[0]
  );
  const { mutate: upload, isPending } = useUploadAdditionalAttachmentMutation(
    voucherId,
    applicationId
  );
  const openAttachment = useOpenAttachment();

  const handleFileSelected = (
    event: React.ChangeEvent<HTMLInputElement>
  ): void => {
    const file = event.target.files?.[0];
    // Allow selecting the same file again
    // eslint-disable-next-line no-param-reassign
    event.target.value = '';
    if (!file) return;

    const title = t('common:error.attachments.title');
    if (!(ATTACHMENT_CONTENT_TYPES as readonly string[]).includes(file.type)) {
      showErrorToast(title, t('common:error.attachments.fileType'));
      return;
    }
    if (file.size > ATTACHMENT_MAX_SIZE) {
      showErrorToast(title, t('common:error.attachments.tooBig'));
      return;
    }
    upload(
      { file, attachmentType },
      {
        onSuccess: () =>
          showSuccessToast(
            t(TITLE_KEY),
            t('common:employerAttachments.success')
          ),
      }
    );
  };

  return (
    <$FormContainer as="section" aria-label={t(TITLE_KEY)}>
      <$Instructions>
        <h3>{t(TITLE_KEY)}</h3>
        <p>{t('common:employerAttachments.instructions')}</p>
      </$Instructions>
      <$TypeGroup
        label={t('common:employerAttachments.typeLabel')}
        direction="horizontal"
      >
        {ATTACHMENT_TYPES.map((type) => (
          <RadioButton
            key={type}
            id={`employer-attachment-type-${type}`}
            name="employer-attachment-type"
            label={t(`common:employerAttachments.${type}`)}
            value={type}
            checked={attachmentType === type}
            onChange={() => setAttachmentType(type)}
            disabled={isPending}
          />
        ))}
      </$TypeGroup>
      <div>
        <$HiddenFileInput
          ref={fileInputRef}
          type="file"
          accept={ATTACHMENT_CONTENT_TYPES.join(',')}
          data-testid="employer-attachment-file-input"
          aria-label={t('common:employerAttachments.chooseFile')}
          onChange={handleFileSelected}
        />
        <Button
          type="button"
          size={ButtonSize.Small}
          iconStart={<IconPlus aria-hidden="true" />}
          disabled={isPending}
          isLoading={isPending}
          loadingText={t('common:employerAttachments.uploading')}
          onClick={() => fileInputRef.current?.click()}
        >
          {t('common:employerAttachments.chooseFile')}
        </Button>
      </div>
      {attachments.length > 0 && (
        <EmployerAttachmentList
          attachments={attachments}
          onOpenAttachment={openAttachment}
        />
      )}
    </$FormContainer>
  );
};

export default EmployerAttachmentForm;
