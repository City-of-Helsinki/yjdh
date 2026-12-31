import axios from 'axios';
import { ButtonPresetTheme } from 'hds-react';
import useRequestAdditionalInfoVerificationQuery from 'kesaseteli/youth/hooks/backend/useRequestAdditionalInfoVerificationQuery';
import useVerifyAdditionalInfoQuery from 'kesaseteli/youth/hooks/backend/useVerifyAdditionalInfoQuery';
import TextInput from 'kesaseteli-shared/components/forms/inputs/TextInput';
import { GetStaticProps, NextPage } from 'next';
import Head from 'next/head';
import { useTranslation } from 'next-i18next';
import React from 'react';
import { FormProvider, useForm } from 'react-hook-form';
import Button from 'shared/components/button/Button';
import Container from 'shared/components/container/Container';
import Heading from 'shared/components/forms/heading/Heading';
import FormSection from 'shared/components/forms/section/FormSection';
import { $Notification } from 'shared/components/notification/Notification.sc';
import PageLoadingSpinner from 'shared/components/pages/PageLoadingSpinner';
import useErrorHandler from 'shared/hooks/useErrorHandler';
import useGoToPage from 'shared/hooks/useGoToPage';
import useRouterQueryParam from 'shared/hooks/useRouterQueryParam';
import getServerSideTranslations from 'shared/i18n/get-server-side-translations';

type FormData = { code: string };

const ConfirmPage: NextPage = () => {
  const { t } = useTranslation();
  const goToPage = useGoToPage();
  const { value: applicationId, isRouterLoading } = useRouterQueryParam('id');
  const requestCode = useRequestAdditionalInfoVerificationQuery(
    applicationId ?? ''
  );
  const verifyCode = useVerifyAdditionalInfoQuery(applicationId ?? '');
  const handleVerificationError = useErrorHandler();
  const methods = useForm<FormData>({ mode: 'onBlur' });
  const [hasDeliveredCode, setHasDeliveredCode] = React.useState(false);

  React.useEffect(() => {
    setHasDeliveredCode(false);
  }, [applicationId]);

  const codeSent = hasDeliveredCode || requestCode.isSuccess;

  const handleRequestCode = (): void => {
    methods.clearErrors('code');
    requestCode.mutate(undefined, {
      onSuccess: () => setHasDeliveredCode(true),
    });
  };

  const title = t('common:verification.title');
  const pageTitle = `${t('common:appName')} - ${title}`;

  if (isRouterLoading) {
    return <PageLoadingSpinner />;
  }

  if (!applicationId) {
    return (
      <Container data-testid="confirm-identity">
        <Head>
          <title>{pageTitle}</title>
        </Head>
        <$Notification
          label={t('common:verification.missingApplicationId')}
          type="alert"
        />
      </Container>
    );
  }

  return (
    <Container data-testid="confirm-identity">
      <Head>
        <title>{pageTitle}</title>
      </Head>
      <Heading size="l" header={title} as="h1" />
      {!codeSent ? (
        <Button
          type="button"
          theme={ButtonPresetTheme.Black}
          onClick={handleRequestCode}
          disabled={requestCode.isPending}
          isLoading={requestCode.isPending}
        >
          {t('common:verification.sendCode')}
        </Button>
      ) : (
        <>
          <p>{t('common:verification.emailSent')}</p>
          <FormProvider {...methods}>
            <form
              noValidate
              onSubmit={methods.handleSubmit((formData) => {
                verifyCode.mutate(formData, {
                  onSuccess: () =>
                    goToPage(
                      `/additional_info?id=${encodeURIComponent(applicationId)}`
                    ),
                  onError: (error) => {
                    if (
                      axios.isAxiosError(error) &&
                      error.response?.status === 400
                    ) {
                      methods.setError('code', {
                        type: 'server',
                        message: t('common:verification.invalidOrExpiredCode'),
                      });
                      return;
                    }
                    handleVerificationError(error);
                  },
                });
              })}
            >
              <FormSection columns={1}>
                <TextInput<FormData>
                  id="code"
                  label={t('common:verification.code')}
                  errorText={
                    methods.formState.errors.code?.message ||
                    (methods.formState.errors.code
                      ? t('common:verification.codeError')
                      : undefined)
                  }
                  registerOptions={{
                    required: true,
                    pattern: /^\d{6}$/,
                  }}
                  autoComplete="one-time-code"
                  inputMode="numeric"
                />
                <Button
                  type="submit"
                  theme={ButtonPresetTheme.Black}
                  disabled={verifyCode.isPending}
                  isLoading={verifyCode.isPending}
                >
                  {t('common:verification.verify')}
                </Button>
              </FormSection>
            </form>
            <Button
              type="button"
              theme={ButtonPresetTheme.Black}
              onClick={handleRequestCode}
              disabled={requestCode.isPending}
              isLoading={requestCode.isPending}
            >
              {t('common:verification.resendCode')}
            </Button>
          </FormProvider>
        </>
      )}
    </Container>
  );
};

export const getStaticProps: GetStaticProps =
  getServerSideTranslations('common');

export default ConfirmPage;
