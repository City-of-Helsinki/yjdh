import { ButtonPresetTheme, NotificationSize } from 'hds-react';
import useCreateAdditionalInfoQuery from 'kesaseteli/youth/hooks/backend/useCreateAdditionalInfoQuery';
import useRegisterInput from 'kesaseteli/youth/hooks/useRegisterInput';
import MultiSelectDropdown from 'kesaseteli-shared/components/forms/inputs/MultiSelectDropdown';
import TextInput from 'kesaseteli-shared/components/forms/inputs/TextInput';
import { ADDITIONAL_INFO_REASON_TYPE } from 'kesaseteli-shared/constants/additional-info-reason-type';
import { useCurrentYearSummerVoucherConfig } from 'kesaseteli-shared/hooks/useCurrentYearSummerVoucherConfig';
import AdditionalInfoFormData from 'kesaseteli-shared/types/additional-info-form-data';
import AdditionalInfoReasonOption from 'kesaseteli-shared/types/additional-info-reason-option';
import CreatedYouthApplication from 'kesaseteli-shared/types/created-youth-application';
import { useTranslation } from 'next-i18next';
import React from 'react';
import SaveFormButton from 'shared/components/forms/buttons/SaveFormButton';
import Heading from 'shared/components/forms/heading/Heading';
import FormSection from 'shared/components/forms/section/FormSection';
import { $GridCell, $Hr } from 'shared/components/forms/section/FormSection.sc';
import { $Notification } from 'shared/components/notification/Notification.sc';
import useErrorHandler from 'shared/hooks/useErrorHandler';
import useGoToPage from 'shared/hooks/useGoToPage';
import { useTheme } from 'styled-components';

type Props = {
  applicationId: CreatedYouthApplication['id'];
};

const AdditionalInfoForm: React.FC<Props> = ({ applicationId }) => {
  const { t } = useTranslation();

  const register = useRegisterInput<AdditionalInfoFormData>('additionalInfo');
  const reasons: AdditionalInfoReasonOption[] = React.useMemo(
    () =>
      ADDITIONAL_INFO_REASON_TYPE.map((type) => ({
        name: type,
        label: t(`common:additionalInfo.reasons.${type}`),
      })),
    [t]
  );

  const { currentConfiguration } = useCurrentYearSummerVoucherConfig();
  const theme = useTheme();
  const goToPage = useGoToPage();
  const handleError = useErrorHandler({
    onAuthError: () =>
      goToPage(`/confirm?id=${encodeURIComponent(applicationId)}`),
  });
  return (
    <>
      <$Notification
        label={t(`common:additionalInfo.notification.confirmed`)}
        type="success"
        size={NotificationSize.Large}
      >
        {t(`common:additionalInfo.notification.confirmedDescription`)}
      </$Notification>
      <Heading size="l" header={t('common:additionalInfo.title')} as="h2" />
      <p>
        {t('common:additionalInfo.paragraph_1', {
          value: currentConfiguration?.voucher_value_in_euros ?? 'x',
        })}
      </p>
      <$Hr />
      <form data-testid="additional-info-form">
        <FormSection columns={1} css={{ paddingTop: theme.spacing.l }}>
          <MultiSelectDropdown<
            AdditionalInfoFormData,
            AdditionalInfoReasonOption
          >
            type="select"
            {...register('additional_info_user_reasons', { required: true })}
            optionLabelField="label"
            options={reasons}
            placeholder={t('common:additionalInfo.form.reasonsPlaceholder')}
            label={t('common:additionalInfo.form.reasons')}
          />
          <TextInput<AdditionalInfoFormData>
            type="textArea"
            {...register('additional_info_description', {
              required: true,
              maxLength: 4096,
            })}
            autoComplete="off"
          />
          <$GridCell>
            <SaveFormButton
              saveQuery={useCreateAdditionalInfoQuery(applicationId)}
              onError={handleError}
              theme={ButtonPresetTheme.Black}
            >
              {t(`common:additionalInfo.form.sendButton`)}
            </SaveFormButton>
          </$GridCell>
        </FormSection>
      </form>
      <p>{t('common:additionalInfo.paragraph_2')}</p>
    </>
  );
};

export default AdditionalInfoForm;
