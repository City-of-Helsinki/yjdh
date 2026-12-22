import Axios from 'axios';
import EmployerApplicationCommunicationView from 'kesaseteli/employer/components/employer-application/EmployerApplicationCommunicationView';
import EmployerApplicationHandlerView from 'kesaseteli/employer/components/employer-application/EmployerApplicationHandlerView';
import withEmployerAuth from 'kesaseteli/employer/hocs/withEmployerAuth';
import useApplicationQuery from 'kesaseteli/employer/hooks/backend/useApplicationQuery';
import useEmployerMessageComposer from 'kesaseteli/employer/hooks/useEmployerMessageComposer';
import type HandlerEmployerApplication from 'kesaseteli/employer/types/HandlerEmployerApplication';
import { GetStaticPaths, GetStaticProps } from 'next';
import Head from 'next/head';
import { useTranslation } from 'next-i18next';
import React from 'react';
import Container from 'shared/components/container/Container';
import FormSectionHeading from 'shared/components/forms/section/FormSectionHeading';
import { $Notification } from 'shared/components/notification/Notification.sc';
import PageLoadingSpinner from 'shared/components/pages/PageLoadingSpinner';
import useRouterQueryParam from 'shared/hooks/useRouterQueryParam';
import getServerSideTranslations from 'shared/i18n/get-server-side-translations';
import styled from 'styled-components';

const $DetailPageWrapper = styled.div`
  // Prevent wide tables or overflow contents from blowing out the grid width
  & > div > div {
    min-width: 0;
  }
`;

type ApplicationViewsProps = {
  applicationId: string;
  application?: HandlerEmployerApplication;
  isDetailNotFound: boolean;
  showDetail: boolean;
};

const EmployerApplicationViews: React.FC<ApplicationViewsProps> = ({
  applicationId,
  application,
  isDetailNotFound,
  showDetail,
}) => {
  const composer = useEmployerMessageComposer(applicationId);

  return (
    <>
      {showDetail && application && (
        <EmployerApplicationHandlerView
          application={application}
          composer={composer}
        />
      )}
      {isDetailNotFound && (
        <EmployerApplicationCommunicationView
          applicationId={applicationId}
          composer={composer}
        />
      )}
    </>
  );
};

export const EmployerApplicationDetail: React.FC = () => {
  const { t } = useTranslation();
  const { value: applicationId, isRouterLoading } = useRouterQueryParam('id');

  const { error, isError, isLoading, isSuccess, data } =
    useApplicationQuery<HandlerEmployerApplication>(applicationId);
  const isDetailNotFound =
    isError &&
    Axios.isAxiosError(error) &&
    error.response?.status === 404;
  const notFound =
    (isError && !isDetailNotFound) || (!applicationId && !isRouterLoading);

  if (isRouterLoading || isLoading) {
    return <PageLoadingSpinner />;
  }

  return (
    <$DetailPageWrapper>
      <Container>
        <Head>
          <title>{t(`common:appName`)}</title>
        </Head>

        <FormSectionHeading
          $colSpan={2}
          header={t('common:handlerApplication.title')}
          as="h2"
        />
        {applicationId && !notFound && (
          <EmployerApplicationViews
            key={applicationId}
            applicationId={applicationId}
            application={data}
            isDetailNotFound={isDetailNotFound}
            showDetail={isSuccess && !isError && Boolean(data)}
          />
        )}
        {notFound && (
          <$Notification
            label={t('common:handlerApplication.notFound')}
            type="alert"
          />
        )}
      </Container>
    </$DetailPageWrapper>
  );
};

export const getStaticProps: GetStaticProps =
  getServerSideTranslations('common');

export const getStaticPaths: GetStaticPaths = async () => ({
  paths: [],
  fallback: 'blocking',
});

export default withEmployerAuth(EmployerApplicationDetail);
