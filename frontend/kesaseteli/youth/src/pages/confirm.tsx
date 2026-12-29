import { ButtonPresetTheme } from 'hds-react';
import useRequestAdditionalInfoVerificationQuery from 'kesaseteli/youth/hooks/backend/useRequestAdditionalInfoVerificationQuery';
import useVerifyAdditionalInfoQuery from 'kesaseteli/youth/hooks/backend/useVerifyAdditionalInfoQuery';
import TextInput from 'kesaseteli-shared/components/forms/inputs/TextInput';
import { GetStaticProps, NextPage } from 'next';
import { useRouter } from 'next/router';
import { useTranslation } from 'next-i18next';
import React from 'react';
import { FormProvider, useForm } from 'react-hook-form';
import Button from 'shared/components/button/Button';
import Container from 'shared/components/container/Container';
import SaveFormButton from 'shared/components/forms/buttons/SaveFormButton';
import Heading from 'shared/components/forms/heading/Heading';
import FormSection from 'shared/components/forms/section/FormSection';
import { $Notification } from 'shared/components/notification/Notification.sc';
import PageLoadingSpinner from 'shared/components/pages/PageLoadingSpinner';
import useRouterQueryParam from 'shared/hooks/useRouterQueryParam';
import getServerSideTranslations from 'shared/i18n/get-server-side-translations';

type FormData = { code: string };

const ConfirmPage: NextPage = () => {
  const { t } = useTranslation();
  const router = useRouter();
  const { value: applicationId, isRouterLoading } = useRouterQueryParam('id');
  const requestCode = useRequestAdditionalInfoVerificationQuery(applicationId ?? '');
  const verifyCode = useVerifyAdditionalInfoQuery(applicationId ?? '');
  const methods = useForm<FormData>({ mode: 'onBlur' });
  const codeSent = requestCode.isSuccess;

  if (isRouterLoading) {
    return <PageLoadingSpinner />;
  }

  if (!applicationId) {
    return (
      <Container data-testid="confirm-identity">
        <$Notification
          label={t('common:verification.missingApplicationId')}
          type="alert"
        />
      </Container>
    );
  }

  return (
    <Container data-testid="confirm-identity">
      <Heading size="l" header={t('common:verification.title')} as="h1" />
      {!codeSent ? (
        <Button
          theme={ButtonPresetTheme.Black}
          onClick={() => requestCode.mutate()}
          isLoading={requestCode.isPending}
        >
          {t('common:verification.sendCode')}
        </Button>
      ) : (
        <>
          <p>{t('common:verification.emailSent')}</p>
          <FormProvider {...methods}>
            <form>
              <FormSection columns={1}>
                <TextInput<FormData>
                  id="code"
                  label={t('common:verification.code')}
                  registerOptions={{
                    required: true,
                    pattern: /^\d{6}$/,
                  }}
                  autoComplete="one-time-code"
                />
                <SaveFormButton
                  saveQuery={verifyCode}
                  theme={ButtonPresetTheme.Black}
                  onSuccess={() =>
                    void router.push(
                      `/${router.locale ?? 'fi'}/additional_info?id=${applicationId}`
                    )
                  }
                >
                  {t('common:verification.verify')}
                </SaveFormButton>
              </FormSection>
            </form>
          </FormProvider>
        </>
      )}
    </Container>
  );
};

export const getStaticProps: GetStaticProps =
  getServerSideTranslations('common');

export default ConfirmPage;
