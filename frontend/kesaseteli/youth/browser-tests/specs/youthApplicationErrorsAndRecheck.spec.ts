import { expectNoWcagViolations } from '../common/accessibility/expectNoWcagViolations';
import { VTJ_MOCK_PROFILES } from '../common/data/vtjProfiles';
import {
  createAdditionalInfoInput,
  createAutoAcceptedApplicationInput,
  createYouthApplicationFormInput,
} from '../common/factories/youthApplication';
import { expect, youthTest } from '../common/fixtures/youthTestFixtures';
import {
  createStatefulYouthApplicationApiMock,
  mockCreateYouthApplication,
} from '../common/mocks/youthApiMocks';
import { getYouthText } from '../common/translations/youthText';

youthTest.describe(
  'Youth application VTJ errors, creation errors, and recheck flows',
  () => {
    youthTest(
      'redirects to inadmissible_data when VTJ reports applicant is dead or SSN not found',
      async ({ page, youthFormPage, notificationPage }) => {
        await createStatefulYouthApplicationApiMock(page);

        await youthFormPage.goto();
        await youthFormPage.submitApplication(
          createYouthApplicationFormInput(VTJ_MOCK_PROFILES.isDead)
        );
        await page.waitForURL(/\/inadmissible_data\/?$/);
        await notificationPage.expectLoaded('inadmissibleData', 'fi');

        await notificationPage.clickGoToFrontPageButton(
          'inadmissibleData',
          'fi'
        );
        await youthFormPage.submitApplication(
          createYouthApplicationFormInput(VTJ_MOCK_PROFILES.vtjNotFound)
        );
        await page.waitForURL(/\/inadmissible_data\/?$/);
        await notificationPage.expectLoaded('inadmissibleData', 'fi');
      }
    );

    youthTest(
      'redirects to /500 error page when VTJ times out',
      async ({ page, youthFormPage, errorPage }) => {
        await createStatefulYouthApplicationApiMock(page);

        await youthFormPage.goto();
        await youthFormPage.submitApplication(
          createYouthApplicationFormInput(VTJ_MOCK_PROFILES.vtjTimeout)
        );
        await page.waitForURL(/\/500\/?$/);
        await errorPage.expectServerErrorLoaded('fi');
      }
    );

    youthTest(
      'redirects to email_in_use and already_assigned on corresponding backend error codes',
      async ({ page, youthFormPage, notificationPage }) => {
        await mockCreateYouthApplication(page, {
          status: 400,
          body: { code: 'email_in_use' },
        });

        await youthFormPage.goto();
        await youthFormPage.submitApplication(
          createAutoAcceptedApplicationInput()
        );
        await page.waitForURL(/\/email_in_use\/?$/);
        await notificationPage.expectLoaded('emailInUse', 'fi');

        await mockCreateYouthApplication(page, {
          status: 400,
          body: { code: 'already_assigned' },
        });
        await notificationPage.clickGoToFrontPageButton('emailInUse', 'fi');
        await youthFormPage.submitApplication(
          createAutoAcceptedApplicationInput()
        );
        await page.waitForURL(/\/already_assigned\/?$/);
        await notificationPage.expectLoaded('alreadyAssigned', 'fi');
      }
    );

    youthTest(
      'asks user to recheck last name, hides force-submit link on edit, and activates after fixing',
      async ({ page, youthFormPage, thankYouPage, notificationPage }) => {
        await createStatefulYouthApplicationApiMock(page);

        await youthFormPage.goto();
        await youthFormPage.submitApplication(
          createYouthApplicationFormInput(
            VTJ_MOCK_PROFILES.vtjDifferentLastName
          )
        );
        await youthFormPage.expectCheckNotificationVisible('fi');
        await expect(youthFormPage.getForceSubmitButton('fi')).toBeVisible();
        await expectNoWcagViolations(
          page,
          'Youth form with please_recheck_data notification and force-submit link'
        );

        // Editing last name hides the recheck warning & force-submit link.
        await youthFormPage.fillTextField(
          'last_name',
          VTJ_MOCK_PROFILES.livesInHelsinki.last_name
        );
        await expect(youthFormPage.getForceSubmitButton('fi')).toBeHidden();

        await youthFormPage.clickSend('fi');
        await thankYouPage.expectThankYouLoaded('fi');
        await thankYouPage.clickActivationLink();
        await page.waitForURL(/\/accepted\/?$/);
        await notificationPage.expectLoaded('accepted', 'fi');
      }
    );

    youthTest(
      'allows force-submitting with request_additional_information=true when last name differs from VTJ',
      async ({ page, youthFormPage, thankYouPage, additionalInfoPage }) => {
        const controller = await createStatefulYouthApplicationApiMock(page);

        await youthFormPage.goto();
        await youthFormPage.submitApplication(
          createYouthApplicationFormInput(
            VTJ_MOCK_PROFILES.vtjDifferentLastName
          )
        );
        await youthFormPage.expectCheckNotificationVisible('fi');
        await youthFormPage.clickForceSubmit('fi');

        await thankYouPage.expectThankYouLoaded('fi');
        const applicationId = await thankYouPage.clickActivationLink();
        await page.waitForURL(
          new RegExp(`/additional_info\\?id=${applicationId}$`)
        );
        await additionalInfoPage.submitAdditionalInfo(
          createAdditionalInfoInput({
            additional_info_user_reasons: ['personal_info_differs_from_vtj'],
            additional_info_description: 'Sukunimeni on vaihtunut hiljattain.',
          })
        );

        const stored = controller.getApplication(applicationId);
        expect(stored?.payload.request_additional_information).toBe(true);
        expect(stored?.additionalInfo).toMatchObject({
          additional_info_user_reasons: ['personal_info_differs_from_vtj'],
          additional_info_description: 'Sukunimeni on vaihtunut hiljattain.',
        });
      }
    );
  }
);

youthTest.describe('Youth application unexpected 400 error toast', () => {
  youthTest.use({ allowUnexpectedErrorToasts: true });

  youthTest(
    'shows generic error toast when backend returns an unknown 400 error',
    async ({ page, youthFormPage }) => {
      await mockCreateYouthApplication(page, {
        status: 400,
        body: { detail: 'Unknown bad request' },
      });

      await youthFormPage.goto();
      await youthFormPage.submitApplication(
        createAutoAcceptedApplicationInput()
      );
      await expect(
        page.getByText(getYouthText('error.generic.label', { lang: 'fi' }))
      ).toBeVisible();
    }
  );
});
