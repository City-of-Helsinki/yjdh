import { VTJ_MOCK_PROFILES } from '../common/data/vtjProfiles';
import {
  create9thGraderSsn,
  createSsnForAge,
  createUpperSecondary1stYearSsn,
} from '../common/factories/ssn';
import {
  createAdditionalInfoInput,
  createAutoAcceptedApplicationInput,
  createYouthApplicationFormInput,
} from '../common/factories/youthApplication';
import { expect, youthTest } from '../common/fixtures/youthTestFixtures';
import { createStatefulYouthApplicationApiMock } from '../common/mocks/youthApiMocks';

youthTest.describe('Youth application stateful lifecycle (mocked)', () => {
  const eligibilityMatrix = [
    {
      label: '9th grader living in Helsinki at listed school -> auto-accepted',
      buildInput: () =>
        createYouthApplicationFormInput({
          ...VTJ_MOCK_PROFILES.livesInHelsinki,
          social_security_number: create9thGraderSsn(),
          is_unlisted_school: false,
        }),
      expectedOutcome: 'accepted' as const,
    },
    {
      label:
        '9th grader living in Helsinki at unlisted school -> auto-accepted',
      buildInput: () =>
        createYouthApplicationFormInput({
          ...VTJ_MOCK_PROFILES.livesInHelsinki,
          social_security_number: create9thGraderSsn(),
          is_unlisted_school: true,
        }),
      expectedOutcome: 'accepted' as const,
    },
    {
      label:
        'upper secondary 1st year living in Helsinki at listed school -> auto-accepted',
      buildInput: () =>
        createYouthApplicationFormInput({
          ...VTJ_MOCK_PROFILES.livesInHelsinki,
          social_security_number: createUpperSecondary1stYearSsn(),
          is_unlisted_school: false,
        }),
      expectedOutcome: 'accepted' as const,
    },
    {
      label:
        'upper secondary 1st year living in Helsinki at unlisted school -> auto-accepted',
      buildInput: () =>
        createYouthApplicationFormInput({
          ...VTJ_MOCK_PROFILES.livesInHelsinki,
          social_security_number: createUpperSecondary1stYearSsn(),
          is_unlisted_school: true,
        }),
      expectedOutcome: 'accepted' as const,
    },
    {
      label:
        '9th grader living outside Helsinki at listed school -> additional info',
      buildInput: () =>
        createYouthApplicationFormInput({
          ...VTJ_MOCK_PROFILES.livesOutsideHelsinki,
          social_security_number: create9thGraderSsn(),
          is_unlisted_school: false,
        }),
      expectedOutcome: 'additional_info' as const,
    },
    {
      label:
        '9th grader living outside Helsinki at unlisted school -> additional info',
      buildInput: () =>
        createYouthApplicationFormInput({
          ...VTJ_MOCK_PROFILES.livesOutsideHelsinki,
          social_security_number: create9thGraderSsn(),
          is_unlisted_school: true,
        }),
      expectedOutcome: 'additional_info' as const,
    },
    {
      label:
        'upper secondary 1st year living outside Helsinki at listed school -> additional info',
      buildInput: () =>
        createYouthApplicationFormInput({
          ...VTJ_MOCK_PROFILES.livesOutsideHelsinki,
          social_security_number: createUpperSecondary1stYearSsn(),
          is_unlisted_school: false,
        }),
      expectedOutcome: 'additional_info' as const,
    },
    {
      label:
        'upper secondary 1st year living outside Helsinki at unlisted school -> additional info',
      buildInput: () =>
        createYouthApplicationFormInput({
          ...VTJ_MOCK_PROFILES.livesOutsideHelsinki,
          social_security_number: createUpperSecondary1stYearSsn(),
          is_unlisted_school: true,
        }),
      expectedOutcome: 'additional_info' as const,
    },
    {
      label: 'underage applicant (12 years old) -> additional info',
      buildInput: () =>
        createYouthApplicationFormInput({
          ...VTJ_MOCK_PROFILES.livesInHelsinki,
          social_security_number: createSsnForAge(12),
        }),
      expectedOutcome: 'additional_info' as const,
    },
    {
      label: 'overage applicant (99 years old) -> additional info',
      buildInput: () =>
        createYouthApplicationFormInput({
          ...VTJ_MOCK_PROFILES.livesInHelsinki,
          social_security_number: createSsnForAge(99),
        }),
      expectedOutcome: 'additional_info' as const,
    },
  ];

  for (const scenario of eligibilityMatrix) {
    youthTest(
      scenario.label,
      async ({
        page,
        youthFormPage,
        thankYouPage,
        notificationPage,
        additionalInfoPage,
      }) => {
        const controller = await createStatefulYouthApplicationApiMock(page);
        const input = scenario.buildInput();

        await youthFormPage.goto();
        await youthFormPage.submitApplication(input);
        await thankYouPage.expectThankYouLoaded('fi');
        const applicationId = await thankYouPage.clickActivationLink();

        if (scenario.expectedOutcome === 'accepted') {
          await page.waitForURL(/\/accepted\/?$/);
          await notificationPage.expectLoaded('accepted', 'fi');
        } else {
          await page.waitForURL(
            new RegExp(`/additional_info\\?id=${applicationId}$`)
          );
          await additionalInfoPage.expectFormLoaded('fi');
        }

        const stored = controller.getApplication(applicationId);
        expect(stored?.payload.is_unlisted_school).toBe(
          input.is_unlisted_school
        );
      }
    );
  }

  youthTest(
    'shows already_activated when trying to activate an already accepted application again',
    async ({ page, youthFormPage, thankYouPage, notificationPage }) => {
      await createStatefulYouthApplicationApiMock(page);

      await youthFormPage.goto();
      await youthFormPage.submitApplication(
        createAutoAcceptedApplicationInput()
      );
      await thankYouPage.expectThankYouLoaded('fi');
      await thankYouPage.clickActivationLink();
      await notificationPage.expectLoaded('accepted', 'fi');

      await page.goBack();
      await thankYouPage.expectThankYouLoaded('fi');
      await thankYouPage.clickActivationLink();
      await page.waitForURL(/\/already_activated\/?$/);
      await notificationPage.expectLoaded('alreadyActivated', 'fi');
    }
  );

  youthTest(
    'shows expired when activation link has expired and allows resubmitting the same application afterwards',
    async ({ page, youthFormPage, thankYouPage, notificationPage }) => {
      const controller = await createStatefulYouthApplicationApiMock(page);
      const application = createAutoAcceptedApplicationInput();

      await youthFormPage.goto();
      await youthFormPage.submitApplication(application);
      await thankYouPage.expectThankYouLoaded('fi');
      const firstId = thankYouPage.getApplicationIdFromUrl();

      // Instantly expire the application instead of sleeping real wall-clock seconds.
      controller.markExpired(firstId);
      await thankYouPage.clickActivationLink();
      await page.waitForURL(/\/expired\/?$/);
      await notificationPage.expectLoaded('expired', 'fi');

      // Re-submit identical application and activate successfully.
      await notificationPage.clickGoToFrontPageButton('expired', 'fi');
      await youthFormPage.submitApplication(application);
      await thankYouPage.expectThankYouLoaded('fi');
      await thankYouPage.clickActivationLink();
      await page.waitForURL(/\/accepted\/?$/);
      await notificationPage.expectLoaded('accepted', 'fi');
    }
  );

  youthTest(
    'blocks duplicate email before activation and duplicate email/SSN after activation',
    async ({ page, youthFormPage, thankYouPage, notificationPage }) => {
      await createStatefulYouthApplicationApiMock(page);
      const firstApp = createAutoAcceptedApplicationInput();

      // 1. Submit first application (not yet activated) and submit second with same email
      await youthFormPage.goto();
      await youthFormPage.submitApplication(firstApp);
      await thankYouPage.expectThankYouLoaded('fi');
      const firstThankYouUrl = page.url();

      await thankYouPage.clickGoToFrontPage('fi');
      await youthFormPage.submitApplication(
        createAutoAcceptedApplicationInput({ email: firstApp.email })
      );
      await page.waitForURL(/\/inadmissible_data\/?$/);
      await notificationPage.expectLoaded('inadmissibleData', 'fi');

      // 2. Activate first application
      await page.goto(firstThankYouUrl);
      await thankYouPage.clickActivationLink();
      await notificationPage.expectLoaded('accepted', 'fi');

      // 3. Re-submit with same email after activation -> inadmissible_data
      await youthFormPage.goto();
      await youthFormPage.submitApplication(
        createAutoAcceptedApplicationInput({ email: firstApp.email })
      );
      await notificationPage.expectLoaded('inadmissibleData', 'fi');

      // 4. Re-submit with same SSN after activation -> inadmissible_data
      await youthFormPage.goto();
      await youthFormPage.submitApplication(
        createAutoAcceptedApplicationInput({
          social_security_number: firstApp.social_security_number,
        })
      );
      await notificationPage.expectLoaded('inadmissibleData', 'fi');
    }
  );

  youthTest(
    'shows already_activated when two applications with different emails share an SSN and both are activated',
    async ({ page, youthFormPage, thankYouPage, notificationPage }) => {
      await createStatefulYouthApplicationApiMock(page);
      const firstApp = createAutoAcceptedApplicationInput();

      await youthFormPage.goto();
      await youthFormPage.submitApplication(firstApp);
      await thankYouPage.expectThankYouLoaded('fi');
      const firstThankYouUrl = page.url();

      await youthFormPage.goto();
      await youthFormPage.submitApplication(
        createAutoAcceptedApplicationInput({
          social_security_number: firstApp.social_security_number,
        })
      );
      await thankYouPage.expectThankYouLoaded('fi');
      await thankYouPage.clickActivationLink();
      await notificationPage.expectLoaded('accepted', 'fi');

      await page.goto(firstThankYouUrl);
      await thankYouPage.expectThankYouLoaded('fi');
      await thankYouPage.clickActivationLink();
      await page.waitForURL(/\/already_activated\/?$/);
      await notificationPage.expectLoaded('alreadyActivated', 'fi');
    }
  );

  youthTest(
    'allows re-submitting with the same SSN and same email after handler rejects the first application',
    async ({
      page,
      youthFormPage,
      thankYouPage,
      additionalInfoPage,
      notificationPage,
    }) => {
      const controller = await createStatefulYouthApplicationApiMock(page);
      const firstApp = createYouthApplicationFormInput({
        ...VTJ_MOCK_PROFILES.livesOutsideHelsinki,
        is_unlisted_school: true,
      });

      await youthFormPage.goto();
      await youthFormPage.submitApplication(firstApp);
      await thankYouPage.expectThankYouLoaded('fi');
      const firstId = await thankYouPage.clickActivationLink();
      await additionalInfoPage.submitAdditionalInfo(
        createAdditionalInfoInput({
          additional_info_user_reasons: [
            'student_in_helsinki_but_not_resident',
            'unlisted_school',
          ],
        })
      );

      // Simulate handler rejecting the application in backend state.
      controller.markRejected(firstId);

      // Re-submit with same SSN and same email (now with auto-accepted Helsinki profile).
      await youthFormPage.goto();
      await youthFormPage.submitApplication(
        createAutoAcceptedApplicationInput({
          social_security_number: firstApp.social_security_number,
          email: firstApp.email,
        })
      );
      await thankYouPage.expectThankYouLoaded('fi');
      await thankYouPage.clickActivationLink();
      await page.waitForURL(/\/accepted\/?$/);
      await notificationPage.expectLoaded('accepted', 'fi');
    }
  );
});
