import { ButtonPresetTheme, IconSignin, NotificationSize } from 'hds-react';
import useLogin from 'kesaseteli/handler/hooks/backend/useLogin';
import { GetServerSideProps, NextPage } from 'next';
import Head from 'next/head';
import { useRouter } from 'next/router';
import { useTranslation } from 'next-i18next';
import React from 'react';
import Button from 'shared/components/button/Button';
import Container from 'shared/components/container/Container';
import { $Notification } from 'shared/components/notification/Notification.sc';
import getServerSideTranslations from 'shared/i18n/get-server-side-translations';

const Login: NextPage = () => {
  const { t } = useTranslation();
  const {
    query: { logout, error, sessionExpired },
  } = useRouter();
  const login = useLogin();

  const notificationLabelKey = React.useMemo((): string => {
    if (logout) {
      return `common:loginPage.logoutMessageLabel`;
    }
    if (error) {
      return `common:loginPage.errorLabel`;
    }
    if (sessionExpired) {
      return `common:loginPage.sessionExpiredLabel`;
    }
    return `common:loginPage.infoLabel`;
  }, [logout, error, sessionExpired]);

  const notificationContent = React.useMemo((): string | null => {
    if (error || logout) {
      return null;
    }
    if (sessionExpired) {
      return t(`common:loginPage.logoutInfoContent`);
    }
    return t(`common:loginPage.infoContent`);
  }, [logout, error, sessionExpired, t]);

  const notificationType = error || sessionExpired ? 'error' : 'info';

  return (
    <Container data-testid="login-page">
      <Head>
        <title>
          {t(notificationLabelKey)} | {t(`common:appName`)}
        </title>
      </Head>
      <$Notification
        label={t(notificationLabelKey)}
        type={notificationType}
        size={NotificationSize.Large}
      >
        {notificationContent}
      </$Notification>
      <Button
        theme={ButtonPresetTheme.Coat}
        iconStart={<IconSignin />}
        onClick={login}
      >
        {t(`common:header.loginLabel`)}
      </Button>
    </Container>
  );
};

export const getServerSideProps: GetServerSideProps =
  getServerSideTranslations('common');

export default Login;
