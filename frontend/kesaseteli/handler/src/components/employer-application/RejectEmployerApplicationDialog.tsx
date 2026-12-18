import {
  ButtonVariant,
  Dialog,
  IconCross,
  Notification,
  NotificationSize,
  RadioButton,
  SelectionGroup,
} from 'hds-react';
import {
  EMPLOYER_APPLICATION_REJECTION_REASONS,
  EmployerApplicationRejectionReason,
} from 'kesaseteli/handler/constants/rejection-reasons';
import { useTranslation } from 'next-i18next';
import React, { useEffect, useState } from 'react';
import Button from 'shared/components/button/Button';
import styled from 'styled-components';

const $DialogIntro = styled.p`
  margin-top: 0;
  margin-bottom: var(--spacing-m);
`;

const $ReasonGroupWrapper = styled.div`
  margin-bottom: var(--spacing-m);
`;

const $OtherReasonNotice = styled(Notification)`
  margin-top: var(--spacing-s);
`;

type Props = {
  id: string;
  isOpen: boolean;
  onClose: () => void;
  onSubmit: (rejectionReason: EmployerApplicationRejectionReason) => void;
  isLoading?: boolean;
  title?: string;
  content?: string;
  submitButtonLabel?: string;
};

const RejectEmployerApplicationDialog: React.FC<Props> = ({
  id,
  isOpen,
  onClose,
  onSubmit,
  isLoading = false,
  title,
  content,
  submitButtonLabel,
}) => {
  const { t } = useTranslation();
  const [selectedReason, setSelectedReason] = useState<
    EmployerApplicationRejectionReason | ''
  >('');

  useEffect(() => {
    if (!isOpen) {
      setSelectedReason('');
    }
  }, [isOpen]);

  const headerId = `${id}-header`;
  const resolvedTitle = title ?? t('common:dialog.rejectEmployer.title');
  const resolvedContent = content ?? t('common:dialog.reject.content');
  const resolvedSubmitLabel =
    submitButtonLabel ?? t('common:dialog.reject.submit');

  const handleClose = (): void => {
    if (!isLoading) {
      onClose();
    }
  };

  const handleSubmit = (): void => {
    if (!selectedReason) {
      return;
    }
    onSubmit(selectedReason);
  };

  return (
    <Dialog
      id={id}
      aria-labelledby={headerId}
      isOpen={isOpen}
      close={handleClose}
      closeButtonLabelText={t('common:utility.close')}
    >
      <Dialog.Header id={headerId} title={resolvedTitle} />
      <Dialog.Content>
        <$DialogIntro>{resolvedContent}</$DialogIntro>
        <$ReasonGroupWrapper>
          <SelectionGroup
            label={t('common:dialog.rejectEmployer.reasonLabel')}
            required
          >
            {EMPLOYER_APPLICATION_REJECTION_REASONS.map((reason) => (
              <RadioButton
                key={reason}
                id={`${id}-reason-${reason}`}
                name={`${id}-rejection-reason`}
                value={reason}
                label={t(`common:employerRejectionReasons.${reason}`)}
                checked={selectedReason === reason}
                onChange={() => setSelectedReason(reason)}
              />
            ))}
          </SelectionGroup>
          {selectedReason === EmployerApplicationRejectionReason.OTHER && (
            <$OtherReasonNotice type="info" size={NotificationSize.Small}>
              {t('common:dialog.rejectEmployer.otherReasonHint')}
            </$OtherReasonNotice>
          )}
        </$ReasonGroupWrapper>
      </Dialog.Content>
      <Dialog.ActionButtons>
        <Button
          variant={ButtonVariant.Danger}
          iconStart={<IconCross aria-hidden />}
          onClick={handleSubmit}
          isLoading={isLoading}
          loadingText={t('common:handlerApplication.saving')}
          disabled={!selectedReason || isLoading}
        >
          {resolvedSubmitLabel}
        </Button>
        <Button
          variant={ButtonVariant.Secondary}
          onClick={handleClose}
          disabled={isLoading}
        >
          {t('common:dialog.cancel')}
        </Button>
      </Dialog.ActionButtons>
    </Dialog>
  );
};

export default RejectEmployerApplicationDialog;
