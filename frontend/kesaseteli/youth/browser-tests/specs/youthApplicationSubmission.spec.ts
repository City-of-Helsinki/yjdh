import { expectNoWcagViolations } from '../common/accessibility/expectNoWcagViolations';
import { DEFAULT_SCHOOLS } from '../common/data/schools';
import { createUpperSecondary1stYearSsn } from '../common/factories/ssn';
import {
  createAdditionalInfoApplicationInput,
  createAutoAcceptedApplicationInput,
} from '../common/factories/youthApplication';
import { expect, youthTest } from '../common/fixtures/youthTestFixtures';
import {
  createStatefulYouthApplicationApiMock,
  mockCreateYouthApplication,
  SubmittedYouthApplicationPayload,
} from '../common/mocks/youthApiMocks';
import { getYouthText } from '../common/translations/youthText';

youthTest.describe(
  'Youth application submission, validation, and localization',
  () => {
    youthTest(
      'submits application with listed school, opens thank-you page, and returns to front page',
      async ({ page, youthFormPage, thankYouPage }) => {
        const capturedPayloads: SubmittedYouthApplicationPayload[] = [];
        const application = createAutoAcceptedApplicationInput({
          school: DEFAULT_SCHOOLS[2],
          is_unlisted_school: false,
        });

        await mockCreateYouthApplication(page, {
          status: 201,
          body: { ...application, id: 'youth-submit-1', language: 'fi' },
          onRequest: (payload) => capturedPayloads.push(payload),
        });

        await youthFormPage.goto();
        await youthFormPage.submitApplication(application);

        await page.waitForURL(/\/thankyou\?id=youth-submit-1$/);
        await thankYouPage.expectThankYouLoaded('fi');
        await expect(thankYouPage.activationLink).toBeVisible();
        await expectNoWcagViolations(
          page,
          'Thank-you page with activation link'
        );

        expect(capturedPayloads).toHaveLength(1);
        expect(capturedPayloads[0]).toMatchObject({
          first_name: application.first_name,
          last_name: application.last_name,
          social_security_number: application.social_security_number,
          postcode: application.postcode,
          school: DEFAULT_SCHOOLS[2],
          is_unlisted_school: false,
          email: application.email,
          phone_number: application.phone_number,
          target_group: '9th_grader',
          language: 'fi',
        });

        await thankYouPage.clickGoToFrontPage('fi');
        await youthFormPage.expectLoaded('fi');
      }
    );

    youthTest(
      'toggles unlisted school checkbox, submits unlisted school, and selects upper secondary target group',
      async ({ page, youthFormPage, thankYouPage }) => {
        const capturedPayloads: SubmittedYouthApplicationPayload[] = [];
        const application = createAutoAcceptedApplicationInput({
          social_security_number: createUpperSecondary1stYearSsn(),
          school: 'Oma listan ulkopuolinen lukio',
          is_unlisted_school: true,
        });

        await mockCreateYouthApplication(page, {
          status: 201,
          body: { ...application, id: 'youth-unlisted-1', language: 'fi' },
          onRequest: (payload) => capturedPayloads.push(payload),
        });

        await youthFormPage.goto();
        await youthFormPage.expectLoaded('fi');

        // Select a listed school first, then toggle unlisted to verify combobox disables
        // and unlisted input appears cleanly.
        await youthFormPage.selectListedSchool(DEFAULT_SCHOOLS[0], 'fi');
        await youthFormPage.toggleUnlistedSchool('fi');
        await expect(
          youthFormPage.getSchoolsDropdownButton('fi')
        ).toBeDisabled();
        await expect(
          youthFormPage.getTextField('unlistedSchool')
        ).toBeVisible();
        await expectNoWcagViolations(
          page,
          'Youth form with unlisted school open'
        );

        await youthFormPage.fillTextField('first_name', application.first_name);
        await youthFormPage.fillTextField('last_name', application.last_name);
        await youthFormPage.fillTextField(
          'social_security_number',
          application.social_security_number
        );
        await youthFormPage.fillTextField('postcode', application.postcode);
        await youthFormPage.fillTextField('unlistedSchool', application.school);
        await youthFormPage.selectTargetGroupForSsn(
          application.social_security_number
        );
        await youthFormPage.fillTextField(
          'phone_number',
          application.phone_number
        );
        await youthFormPage.fillTextField('email', application.email);
        await youthFormPage.acceptTerms();
        await youthFormPage.clickSend('fi');

        await page.waitForURL(/\/thankyou\?id=youth-unlisted-1$/);
        await thankYouPage.expectThankYouLoaded('fi');

        expect(capturedPayloads).toHaveLength(1);
        expect(capturedPayloads[0]).toMatchObject({
          school: 'Oma listan ulkopuolinen lukio',
          is_unlisted_school: true,
          target_group: 'upper_secondary_1st_year',
        });
      }
    );

    youthTest(
      'shows client-side required field errors and backend field validation summary',
      async ({ page, youthFormPage }) => {
        const application = createAutoAcceptedApplicationInput();
        await mockCreateYouthApplication(page, {
          status: 400,
          body: {
            email: ['Enter a valid email address.'],
            postcode: ['Enter a valid value.'],
          },
        });

        await youthFormPage.goto();
        await youthFormPage.expectLoaded('fi');

        // Client-side validation on empty submit
        await youthFormPage.clickSend('fi');
        await expect(
          youthFormPage.form
            .getByText(getYouthText('errors.required', { lang: 'fi' }))
            .first()
        ).toBeVisible();
        await expectNoWcagViolations(
          page,
          'Youth form with client-side validation errors'
        );

        // Fill valid form and receive backend 400 field validation errors
        await youthFormPage.submitApplication(application);
        await youthFormPage.expectCheckNotificationVisible('fi');
        await expect(
          youthFormPage.form
            .getByText(
              new RegExp(
                getYouthText('youthApplication.form.email', { lang: 'fi' }),
                'i'
              )
            )
            .first()
        ).toBeVisible();
        await expectNoWcagViolations(
          page,
          'Youth form with backend validation error summary'
        );
      }
    );

    youthTest(
      'submits in Swedish and activates into Swedish accepted page',
      async ({
        page,
        headerNavigation,
        youthFormPage,
        thankYouPage,
        notificationPage,
      }) => {
        const controller = await createStatefulYouthApplicationApiMock(page);
        const application = createAutoAcceptedApplicationInput();

        await youthFormPage.goto('fi');
        await youthFormPage.expectLoaded('fi');
        await headerNavigation.changeLanguage('sv');
        await page.waitForURL(/\/sv\/?$/);

        await youthFormPage.submitApplication(application, 'sv');
        await page.waitForURL(/\/sv\/thankyou\?id=/);
        await thankYouPage.expectThankYouLoaded('sv');

        const applicationId = await thankYouPage.clickActivationLink();
        await page.waitForURL(/\/sv\/accepted\/?$/);
        await notificationPage.expectLoaded('accepted', 'sv');

        expect(controller.getApplication(applicationId)?.payload.language).toBe(
          'sv'
        );
      }
    );

    youthTest(
      'submits in English and activates into English additional info form',
      async ({
        page,
        headerNavigation,
        youthFormPage,
        thankYouPage,
        additionalInfoPage,
      }) => {
        const controller = await createStatefulYouthApplicationApiMock(page);
        const application = createAdditionalInfoApplicationInput();

        await youthFormPage.goto('fi');
        await youthFormPage.expectLoaded('fi');
        await headerNavigation.changeLanguage('en');
        await page.waitForURL(/\/en\/?$/);

        await youthFormPage.submitApplication(application, 'en');
        await page.waitForURL(/\/en\/thankyou\?id=/);
        await thankYouPage.expectThankYouLoaded('en');

        const applicationId = await thankYouPage.clickActivationLink();
        await page.waitForURL(
          new RegExp(`/en/additional_info\\?id=${applicationId}$`)
        );
        await additionalInfoPage.expectFormLoaded('en');

        expect(controller.getApplication(applicationId)?.payload.language).toBe(
          'en'
        );
      }
    );
  }
);
