import { Notification, Tab, TabList, TabPanel } from 'hds-react';
import useMediaQuery from 'kesaseteli/employer/hooks/useMediaQuery';
import { EmployerApplicationStatus } from 'kesaseteli-shared/constants/employer-application-status';
import { useTranslation } from 'next-i18next';
import React, { useState } from 'react';
import { useTheme } from 'styled-components';

import useExternalMessagesQuery from '../../hooks/backend/useExternalMessagesQuery';
import useMarkMessagesReadMutation from '../../hooks/backend/useMarkMessagesReadMutation';
import useUnreadMessagesCountQuery from '../../hooks/backend/useUnreadMessagesCountQuery';
import type { EmployerMessageComposer } from '../../hooks/useEmployerMessageComposer';
import type HandlerEmployerApplication from '../../types/HandlerEmployerApplication';
import { HandlerSummerVoucher } from '../../types/HandlerEmployerApplication';
import {
  $CompanySection,
  $ContactSection,
  $InvoicerSection,
  $MessagesSection,
  $PanelGrid,
  $PaymentSection,
  $SpacedNotification,
  $StatusSection,
  $StickyTabs,
  $VoucherSection,
  $YouthSection,
} from './EmployerApplicationHandlerView.sc';
import EmployerApplicationMessageList from './EmployerApplicationMessageList';
import EmployerApplicationStatusSection from './EmployerApplicationStatusFieldsSection';
import EmployerAttachmentForm from './EmployerAttachmentForm';
import EmployerCompanyFieldsSection from './EmployerCompanyFieldsSection';
import EmployerContactPersonFieldsSection from './EmployerContactPersonFieldsSection';
import EmployerInvoicerFieldsSection from './EmployerInvoicerFieldsSection';
import EmployerMessageForm from './EmployerMessageForm';
import EmployerPaymentFieldsSection from './EmployerPaymentFieldsSection';
import EmployerVoucherFieldsSection from './EmployerVoucherFieldsSection';
import YouthInfoFieldsSection from './YouthInfoFieldsSection';

type EmployerApplicationHandlerViewProps = {
  application: HandlerEmployerApplication;
  composer: EmployerMessageComposer;
};

type EmployerApplicationPanelProps = {
  application: HandlerEmployerApplication;
  voucher?: HandlerSummerVoucher;
  messageDraft: string;
  onMessageDraftChange: (value: string) => void;
  isMessagePending: boolean;
  onSubmitMessage: (content: string) => void;
};

const EmployerApplicationPanel: React.FC<EmployerApplicationPanelProps> = ({
  application,
  voucher,
  messageDraft,
  onMessageDraftChange,
  isMessagePending,
  onSubmitMessage,
}) => {
  const { data: messages } = useExternalMessagesQuery(application.id);
  const { t } = useTranslation();

  return (
    <$PanelGrid $hasVoucher={Boolean(voucher)}>
      <$StatusSection>
        <EmployerApplicationStatusSection
          application={application}
          withoutTitle
        />
      </$StatusSection>
      <$CompanySection>
        <EmployerCompanyFieldsSection application={application} />
      </$CompanySection>
      {voucher && (
        <>
          <$VoucherSection>
            <EmployerVoucherFieldsSection voucher={voucher} />
          </$VoucherSection>
          <$YouthSection>
            <YouthInfoFieldsSection voucher={voucher} />
          </$YouthSection>
        </>
      )}
      <$ContactSection>
        <EmployerContactPersonFieldsSection application={application} />
      </$ContactSection>
      <$PaymentSection>
        <EmployerPaymentFieldsSection application={application} />
      </$PaymentSection>
      <$InvoicerSection>
        <EmployerInvoicerFieldsSection application={application} />
      </$InvoicerSection>
      <$MessagesSection>
        <h2>{t('common:handlerApplication.messages')}</h2>
        {application.status !== EmployerApplicationStatus.DRAFT && (
          <>
            {voucher?.id && (
              <EmployerAttachmentForm
                voucherId={voucher.id}
                applicationId={application.id}
                attachments={voucher.attachments ?? []}
              />
            )}
            <EmployerMessageForm
              draft={messageDraft}
              onDraftChange={onMessageDraftChange}
              isPending={isMessagePending}
              onSubmit={onSubmitMessage}
            />
          </>
        )}
        <EmployerApplicationMessageList messages={messages} />
      </$MessagesSection>
    </$PanelGrid>
  );
};

/**
 * Renders the handler's detail view of an employer application.
 *
 * Supports both modern 1-to-1 application-voucher layouts and historical/legacy
 * multi-voucher layouts (via a tabbed interface).
 */
const EmployerApplicationHandlerView: React.FC<
  EmployerApplicationHandlerViewProps
> = ({ application, composer }) => {
  const { t } = useTranslation();
  const theme = useTheme();
  const isMobile = useMediaQuery(`(max-width: ${theme.breakpoints.m})`);
  const [isNotificationOpen, setIsNotificationOpen] = useState(true);
  const [isMessageNotificationOpen, setIsMessageNotificationOpen] =
    useState(true);
  const {
    draft: messageDraft,
    onDraftChange: setMessageDraft,
    isPending: isMessagePending,
    submitMessage,
  } = composer;
  const { data: unreadCountData } = useUnreadMessagesCountQuery(application.id);
  const { mutate: markMessagesRead } = useMarkMessagesReadMutation(
    application.id
  );

  const closeLabel = 'common:common.close';
  const bottomRight = 'bottom-right';

  React.useEffect(() => {
    if (unreadCountData && unreadCountData.count > 0) {
      markMessagesRead();
    }
  }, [markMessagesRead, unreadCountData]);

  const vouchers = application.summer_vouchers;
  const showMessageNotification =
    isMessageNotificationOpen && unreadCountData && unreadCountData.count > 0;
  const messageNotification = showMessageNotification ? (
    <$SpacedNotification
      label={t('common:newMessages.title')}
      type="info"
      position={isMobile ? bottomRight : 'inline'}
      dismissible={isMobile}
      closeButtonLabelText={t(closeLabel)}
      onClose={() => setIsMessageNotificationOpen(false)}
    >
      {t('common:newMessages.text')}
    </$SpacedNotification>
  ) : null;

  if (vouchers.length === 0) {
    return (
      <>
        {messageNotification}
        <$SpacedNotification
          data-testid="no-vouchers"
          label={t('common:handlerApplication.noVouchersNotification')}
          type="info"
        />
        <EmployerApplicationPanel
          application={application}
          messageDraft={messageDraft}
          onMessageDraftChange={setMessageDraft}
          isMessagePending={isMessagePending}
          onSubmitMessage={submitMessage}
        />
      </>
    );
  }

  if (vouchers.length === 1) {
    const voucher = vouchers[0];

    return (
      <>
        {messageNotification}
        <EmployerApplicationPanel
          application={application}
          voucher={voucher}
          messageDraft={messageDraft}
          onMessageDraftChange={setMessageDraft}
          isMessagePending={isMessagePending}
          onSubmitMessage={submitMessage}
        />
      </>
    );
  }

  return (
    <>
      {messageNotification}
      {isNotificationOpen && vouchers.length > 1 && (
        <Notification
          label={t('common:handlerApplication.multipleVouchersNotification')}
          type="info"
          position={isMobile ? bottomRight : 'inline'}
          dismissible={isMobile}
          closeButtonLabelText={t(closeLabel)}
          onClose={() => setIsNotificationOpen(false)}
        />
      )}
      <$StickyTabs initiallyActiveTab={0}>
        <TabList>
          {vouchers.map((voucher, index) => (
            <Tab key={voucher.id || index}>
              {t('common:handlerApplication.voucherTab', {
                number: index + 1,
              })}
            </Tab>
          ))}
        </TabList>
        {vouchers.map((voucher, index) => (
          <TabPanel key={voucher.id || index}>
            <EmployerApplicationPanel
              application={application}
              voucher={voucher}
              messageDraft={messageDraft}
              onMessageDraftChange={setMessageDraft}
              isMessagePending={isMessagePending}
              onSubmitMessage={submitMessage}
            />
          </TabPanel>
        ))}
      </$StickyTabs>
    </>
  );
};

export default EmployerApplicationHandlerView;
