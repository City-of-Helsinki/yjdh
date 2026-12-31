import { screen } from '@testing-library/react';
import { axe } from 'jest-axe';
import {
  expectToGetSummerVoucherConfigurationFromBackend,
  expectToGetYouthApplicationStatus,
  expectToGetYouthApplicationStatusErrorFromBackend,
} from 'kesaseteli/youth/__tests__/utils/backend/backend-nocks';
import getAdditionalInfoPageApi from 'kesaseteli/youth/__tests__/utils/components/get-additional-info-page-api';
import renderPage from 'kesaseteli/youth/__tests__/utils/components/render-page';
import AdditionalInfoPage from 'kesaseteli/youth/pages/additional_info';
import headerApi from 'kesaseteli-shared/__tests__/utils/component-apis/header-api';
import renderComponent from 'kesaseteli-shared/__tests__/utils/components/render-component';
import { fakeAdditionalInfoApplication } from 'kesaseteli-shared/__tests__/utils/fake-objects';
import SLOW_JEST_TIMEOUT from 'kesaseteli-shared/__tests__/utils/slow-jest-timeout';
import { YouthApplicationStatus } from 'kesaseteli-shared/constants/youth-application-status';
import React from 'react';
import { waitFor } from 'shared/__tests__/utils/test-utils';
import { DEFAULT_LANGUAGE } from 'shared/i18n/i18n';

describe('frontend/kesaseteli/youth/src/pages/additional_info.tsx', () => {
  const APPLICATION_ID = 'abc-123';

  it('should not violate accessibility', async () => {
    const {
      renderResult: { container },
    } = renderComponent(<AdditionalInfoPage />, { query: {} });
    const results = await axe(container);
    expect(results).toHaveNoViolations();
  });

  it(`shows error toast when backend returns bad request`, async () => {
    expectToGetYouthApplicationStatusErrorFromBackend(APPLICATION_ID, 400);
    renderPage(AdditionalInfoPage, { query: { id: APPLICATION_ID } });
    await headerApi.expectations.errorToastIsShown();
  });

  it(`redirects to 500 -error page when backend returns unexpected error`, async () => {
    expectToGetYouthApplicationStatusErrorFromBackend(APPLICATION_ID, 500);
    const spyPush = jest.fn();
    renderPage(AdditionalInfoPage, {
      push: spyPush,
      query: { id: APPLICATION_ID },
    });
    await waitFor(() =>
      expect(spyPush).toHaveBeenCalledWith(
        `/${DEFAULT_LANGUAGE}/500`,
        undefined,
        { shallow: false }
      )
    );
  });

  it(`shows that application is not found when id query param is not present`, async () => {
    renderPage(AdditionalInfoPage, { query: {} });
    await screen.findByTestId('additional-info');
    await getAdditionalInfoPageApi().expectations.notificationIsPresent(
      'notFound'
    );
  });

  it(`shows that application is not found when backend returns 404`, async () => {
    expectToGetYouthApplicationStatusErrorFromBackend(APPLICATION_ID, 404);
    renderPage(AdditionalInfoPage, { query: { id: APPLICATION_ID } });
    await getAdditionalInfoPageApi().expectations.notificationIsPresent(
      'notFound'
    );
  });

  describe(`when application status is "additional_information_requested"`, () => {
    it('shows additional info form', async () => {
      expectToGetSummerVoucherConfigurationFromBackend();
      expectToGetYouthApplicationStatus(APPLICATION_ID, {
        status: YouthApplicationStatus.ADDITIONAL_INFORMATION_REQUESTED,
      });
      renderPage(AdditionalInfoPage, {
        query: { id: APPLICATION_ID },
      });
      const additionalInfoPageApi = getAdditionalInfoPageApi();
      await additionalInfoPageApi.expectations.formIsPresent();
    });
  });

  for (const status of [
    YouthApplicationStatus.ADDITIONAL_INFORMATION_PROVIDED,
    YouthApplicationStatus.ACCEPTED,
    YouthApplicationStatus.REJECTED,
  ] as YouthApplicationStatus[]) {
    describe(`when application status is "${status as string}"`, () => {
      it('shows that additional info is sent', async () => {
        expectToGetYouthApplicationStatus(APPLICATION_ID, { status });
        renderPage(AdditionalInfoPage, {
          query: { id: APPLICATION_ID },
        });
        const additionalInfoPageApi = getAdditionalInfoPageApi();
        await additionalInfoPageApi.expectations.notificationIsPresent('sent');
      });
    });
  }

  for (const status of [
    YouthApplicationStatus.SUBMITTED,
  ] as YouthApplicationStatus[]) {
    describe(`when application status is "${status as string}"`, () => {
      it('shows that application is not found', async () => {
        expectToGetYouthApplicationStatus(APPLICATION_ID, { status });
        renderPage(AdditionalInfoPage, {
          query: { id: APPLICATION_ID },
        });
        const additionalInfoPageApi = getAdditionalInfoPageApi();
        await additionalInfoPageApi.expectations.notificationIsPresent(
          'notFound'
        );
      });
    });
  }
  describe(`when submitting form`, () => {
    it(`shows errors if empty values`, async () => {
      expectToGetSummerVoucherConfigurationFromBackend();
      expectToGetYouthApplicationStatus(APPLICATION_ID, {
        status: YouthApplicationStatus.ADDITIONAL_INFORMATION_REQUESTED,
      });
      renderPage(AdditionalInfoPage, {
        query: { id: APPLICATION_ID },
      });
      const additionalInfoPageApi = getAdditionalInfoPageApi(APPLICATION_ID);
      await additionalInfoPageApi.expectations.formIsPresent();
      await additionalInfoPageApi.actions.clickSendButton();
      await additionalInfoPageApi.expectations.exceptionTypeDropDownHasError(
        /tieto puuttuu/i
      );
      await additionalInfoPageApi.expectations.textInputHasError(
        'additional_info_description',
        /tieto puuttuu/i
      );
    });

    describe(`sends filled form data to the backend`, () => {
      it(
        `with default language`,
        async () => {
          expectToGetSummerVoucherConfigurationFromBackend();
          expectToGetYouthApplicationStatus(APPLICATION_ID, {
            status: YouthApplicationStatus.ADDITIONAL_INFORMATION_REQUESTED,
          });
          renderPage(AdditionalInfoPage, {
            query: { id: APPLICATION_ID },
          });
          const { additional_info_description, additional_info_user_reasons } =
            fakeAdditionalInfoApplication();
          const additionalInfoPageApi =
            getAdditionalInfoPageApi(APPLICATION_ID);
          await additionalInfoPageApi.expectations.formIsPresent();
          await additionalInfoPageApi.actions.clickAndSelectReasonsFromDropdown(
            additional_info_user_reasons
          );
          await additionalInfoPageApi.actions.inputDescription(
            additional_info_description
          );
          await additionalInfoPageApi.actions.clickSendButton(200);
          await additionalInfoPageApi.expectations.notificationIsPresent(
            'sent'
          );
        },
        SLOW_JEST_TIMEOUT
      );

      it(
        `with changed language`,
        async () => {
          expectToGetSummerVoucherConfigurationFromBackend();
          expectToGetYouthApplicationStatus(APPLICATION_ID, {
            status: YouthApplicationStatus.ADDITIONAL_INFORMATION_REQUESTED,
          });
          renderPage(AdditionalInfoPage, {
            query: { id: APPLICATION_ID },
            locale: 'sv',
          });
          const { additional_info_description, additional_info_user_reasons } =
            fakeAdditionalInfoApplication();
          const additionalInfoPageApi = getAdditionalInfoPageApi(
            APPLICATION_ID,
            {
              language: 'sv',
            }
          );
          await additionalInfoPageApi.expectations.formIsPresent();
          await additionalInfoPageApi.actions.clickAndSelectReasonsFromDropdown(
            additional_info_user_reasons
          );
          await additionalInfoPageApi.actions.inputDescription(
            additional_info_description
          );
          await additionalInfoPageApi.actions.clickSendButton(200);
          await additionalInfoPageApi.expectations.notificationIsPresent(
            'sent'
          );
        },
        SLOW_JEST_TIMEOUT
      );

      it(
        `redirects to 500 -error page when backend returns unexpected error on submit`,
        async () => {
          expectToGetSummerVoucherConfigurationFromBackend();
          expectToGetYouthApplicationStatus(APPLICATION_ID, {
            status: YouthApplicationStatus.ADDITIONAL_INFORMATION_REQUESTED,
          });
          const spyPush = jest.fn();
          renderPage(AdditionalInfoPage, {
            query: { id: APPLICATION_ID },
            push: spyPush,
          });
          const { additional_info_description, additional_info_user_reasons } =
            fakeAdditionalInfoApplication();
          const additionalInfoPageApi =
            getAdditionalInfoPageApi(APPLICATION_ID);
          await additionalInfoPageApi.expectations.formIsPresent();
          await additionalInfoPageApi.actions.clickAndSelectReasonsFromDropdown(
            additional_info_user_reasons
          );
          await additionalInfoPageApi.actions.inputDescription(
            additional_info_description
          );
          await additionalInfoPageApi.actions.clickSendButton(500);
          await waitFor(() =>
            expect(spyPush).toHaveBeenCalledWith(
              `/${DEFAULT_LANGUAGE}/500`,
              undefined,
              { shallow: false }
            )
          );
        },
        SLOW_JEST_TIMEOUT
      );

      it(
        `redirects to confirm page when backend returns 403 on submit`,
        async () => {
          expectToGetSummerVoucherConfigurationFromBackend();
          expectToGetYouthApplicationStatus(APPLICATION_ID, {
            status: YouthApplicationStatus.ADDITIONAL_INFORMATION_REQUESTED,
          });
          const spyPush = jest.fn();
          renderPage(AdditionalInfoPage, {
            query: { id: APPLICATION_ID },
            push: spyPush,
          });
          const { additional_info_description, additional_info_user_reasons } =
            fakeAdditionalInfoApplication();
          const additionalInfoPageApi =
            getAdditionalInfoPageApi(APPLICATION_ID);
          await additionalInfoPageApi.expectations.formIsPresent();
          await additionalInfoPageApi.actions.clickAndSelectReasonsFromDropdown(
            additional_info_user_reasons
          );
          await additionalInfoPageApi.actions.inputDescription(
            additional_info_description
          );
          await additionalInfoPageApi.actions.clickSendButton(403);
          await waitFor(() =>
            expect(spyPush).toHaveBeenCalledWith(
              `/${DEFAULT_LANGUAGE}/confirm?id=${APPLICATION_ID}`,
              undefined,
              { shallow: false }
            )
          );
        },
        SLOW_JEST_TIMEOUT
      );

      it('throws an error if clicking send button without application id', async () => {
        const additionalInfoPageApi = getAdditionalInfoPageApi();
        await expect(
          additionalInfoPageApi.actions.clickSendButton()
        ).rejects.toThrow('you forgot to give application id');
      });
    });
  });
});
