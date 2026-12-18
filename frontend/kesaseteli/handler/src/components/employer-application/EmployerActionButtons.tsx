import {
  ButtonPresetTheme,
  ButtonVariant,
  IconCheck,
  IconCross,
  Notification,
} from 'hds-react';
import {
  $ActionsContainer,
  $ActionsHeading,
  $ButtonsRow,
} from 'kesaseteli/handler/components/form/ActionButtons.sc';
import { EmployerApplicationRejectionReason } from 'kesaseteli/handler/constants/rejection-reasons';
import useCompleteEmployerApplicationQuery from 'kesaseteli/handler/hooks/backend/useCompleteEmployerApplicationQuery';
import useAssignee from 'kesaseteli/handler/hooks/useAssignee';
import HandlerEmployerApplication from 'kesaseteli/handler/types/HandlerEmployerApplication';
import { EmployerApplicationStatus } from 'kesaseteli-shared/constants/employer-application-status';
import { useTranslation } from 'next-i18next';
import React, { useCallback, useState } from 'react';
import Button from 'shared/components/button/Button';
import { GridCellProps } from 'shared/components/forms/section/FormSection.sc';
import useConfirm from 'shared/hooks/useConfirm';
import styled from 'styled-components';

import RejectEmployerApplicationDialog from './RejectEmployerApplicationDialog';

const $StatusNotification = styled(Notification)`
  margin-bottom: var(--spacing-m);
`;

type Props = GridCellProps & {
  application: HandlerEmployerApplication;
  disabled?: boolean;
  showNotification?: boolean;
};

const ICONS = {
  accept: <IconCheck aria-hidden />,
  reject: <IconCross aria-hidden />,
};

const EmployerActionButtons: React.FC<Props> = ({
  application,
  disabled = false,
  showNotification = false,
  ...gridCellprops
}) => {
  const { t } = useTranslation();
  const { id, assignee, status } = application;
  const { confirm } = useConfirm();
  const [isRejectDialogOpen, setIsRejectDialogOpen] = useState(false);
  const { isPending, mutate } = useCompleteEmployerApplicationQuery(id, {
    onSuccess: () => {
      setIsRejectDialogOpen(false);
    },
  });
  const { isAssignee } = useAssignee(assignee);

  const isErrorInPayment =
    status === EmployerApplicationStatus.ERROR_IN_PAYMENT;

  const handleAccept = useCallback(async (): Promise<void> => {
    const isConfirmed = await confirm({
      header: t('common:dialog.accept.title'),
      content: t('common:dialog.accept.content'),
      submitButtonLabel: t('common:dialog.accept.submit'),
      submitButtonIcon: ICONS.accept,
      submitButtonVariant: ButtonVariant.Primary,
    });
    if (isConfirmed) {
      mutate({ type: 'accept' });
    }
  }, [confirm, t, mutate]);

  const handleRejectOpen = useCallback(() => {
    setIsRejectDialogOpen(true);
  }, []);

  const handleRejectClose = useCallback(() => {
    setIsRejectDialogOpen(false);
  }, []);

  const handleRejectSubmit = useCallback(
    (rejectionReason: EmployerApplicationRejectionReason) => {
      mutate({ type: 'reject', rejection_reason: rejectionReason });
    },
    [mutate]
  );

  const isAcceptDisabled =
    disabled || isPending || !isAssignee || isErrorInPayment;
  const isRejectDisabled = isErrorInPayment
    ? isPending
    : disabled || isPending || !isAssignee;

  return (
    <$ActionsContainer {...gridCellprops}>
      <$ActionsHeading id="action-buttons-heading">
        {t('common:handlerApplication.actionsTitle')}
      </$ActionsHeading>
      {isErrorInPayment && (
        <$StatusNotification
          type="alert"
          label={t(`common:applicationList.employer.status.${status}`)}
        >
          {t(
            'common:handlerApplication.statusTooltip.employer.errorInPaymentActionHint'
          )}
        </$StatusNotification>
      )}
      {showNotification && !isErrorInPayment && (
        <$StatusNotification
          type="info"
          label={t(`common:applicationList.employer.status.${status}`)}
        >
          {t(
            'common:handlerApplication.statusTooltip.employer.noActionsAvailable'
          )}
        </$StatusNotification>
      )}
      <$ButtonsRow aria-labelledby="action-buttons-heading">
        <Button
          loadingText={t('common:handlerApplication.saving')}
          theme={ButtonPresetTheme.Coat}
          iconStart={ICONS.accept}
          onClick={handleAccept}
          isLoading={isPending}
          disabled={isAcceptDisabled}
        >
          {t('common:handlerApplication.accept')}
        </Button>
        <Button
          variant={ButtonVariant.Danger}
          iconStart={ICONS.reject}
          onClick={handleRejectOpen}
          loadingText={t('common:handlerApplication.saving')}
          isLoading={isPending}
          disabled={isRejectDisabled}
        >
          {t('common:handlerApplication.reject')}
        </Button>
      </$ButtonsRow>
      <RejectEmployerApplicationDialog
        id={`reject-employer-application-dialog-${id}`}
        isOpen={isRejectDialogOpen}
        onClose={handleRejectClose}
        onSubmit={handleRejectSubmit}
        isLoading={isPending}
      />
    </$ActionsContainer>
  );
};

export default EmployerActionButtons;
