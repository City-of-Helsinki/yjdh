import getActivationLinkExpirationSeconds from 'kesaseteli/youth/utils/get-activation-link-expiration-seconds';
import { YouthApplicationStatus } from 'kesaseteli-shared/constants/youth-application-status';

import { VTJ_MOCK_PROFILES } from '../common/data/vtjProfiles';
import {
  create9thGraderSsn,
  createSsnForAge,
  createUpperSecondary1stYearSsn,
} from '../common/factories/ssn';
import {
  createAdditionalInfoApplicationInput,
  createAdditionalInfoInput,
  createAutoAcceptedApplicationInput,
  createYouthApplicationFormInput,
} from '../common/factories/youthApplication';
import {
  expect,
  realBackendE2eTest,
} from '../common/fixtures/youthTestFixtures';

/**
 * Full real-backend Youth Application lifecycle E2E suite.
 *
 * Replaces the legacy TestCafe `youth-application.testcafe.ts` and
 * `handler-application.testcafe.ts` suites WITHOUT navigating into Handler UI:
 * all browser interactions stay inside Youth UI, while backend state checks and
 * handler `accept` / `reject` transitions run directly against the Django REST
 * API via Playwright's isolated `APIRequestContext` (`backendHandlerApi`).
 *
 * What is REAL (not mocked):
 *   - Running Next.js Youth UI server (`YOUTH_URL`) and real Chromium browser
 *     navigation (no `page.route` network interception).
 *   - Real Django backend (`NEXT_PUBLIC_BACKEND_URL`), PostgreSQL persistence,
 *     DRF serializers/validators, CSRF checks, HTTP 302 activation redirects,
 *     and real `/v1/schools/` & `/v1/summer_voucher_configuration/` DB records.
 *
 * What is MOCKED (server-side in Django via `NEXT_PUBLIC_MOCK_FLAG=True`, NOT in Playwright):
 *   - External VTJ integration: Django's built-in mock VTJ service responds
 *     based on synthetic test names (`VTJ-testi Kotikunta Helsinki`,
 *     `VTJ-testi Kotikunta Utsjoki`, `VTJ-testi Kuollut`, `VTJ-testi Ei löydy`,
 *     `VTJ-testi Ei vastaa`, `VTJ-testi Väärä sukunimi`).
 *   - Handler ADFS authentication: `backendHandlerApi` calls Django's
 *     `MockOAuth2CallbackView` (`/oauth2/callback?code=mock_adfs_code`) to obtain
 *     an authenticated staff session cookie in an isolated `APIRequestContext`.
 *   - Activation email shortcut: Youth UI exposes the direct `AKTIVOI` link on
 *     `/thankyou?id=<id>` instead of requiring SMTP inbox polling.
 *
 * Required API / Environment Preconditions:
 *   - Youth UI (`YOUTH_URL`) and Django backend (`NEXT_PUBLIC_BACKEND_URL`)
 *     running with `NEXT_PUBLIC_MOCK_FLAG=True` and `NEXT_PUBLIC_DISABLE_VTJ=False`.
 *   - Current-year `SummerVoucherConfiguration` (with target groups) and schools
 *     seeded in the Django database.
 *   - For the conditional activation-link expiration tests: both frontend
 *     (`NEXT_PUBLIC_ACTIVATION_LINK_EXPIRATION_SECONDS`) and backend
 *     (`ACTIVATION_LINK_EXPIRATION_SECONDS`) configured to `<= 30` seconds
 *     (local `.env.kesaseteli-youth` uses `15`). Tests skip cleanly otherwise.
 *
 * Expected API / Database End Result:
 *   - Each test generates unique randomized SSNs and emails to prevent
 *     cross-test collisions and verifies the persisted `YouthApplication` record
 *     (`status`, personal fields, `is_unlisted_school`,
 *     `additional_info_user_reasons`, `additional_info_description`,
 *     `summer_voucher_serial_number`, `handler`, `handled_at`, and VTJ JSON)
 *     via `GET /v1/youthapplications/:id/`.
 */
const MAX_REALTIME_EXPIRATION_WAIT_SECONDS = 30;

realBackendE2eTest.describe(
  'Real-backend youth application lifecycle E2E',
  () => {
    realBackendE2eTest.beforeEach(
      async ({ youthFormPage, acceptCookieBannerIfVisible }) => {
        await youthFormPage.goto('fi');
        await acceptCookieBannerIfVisible();
      }
    );

    const eligibilityMatrix = [
      {
        label: '9th grader in Helsinki at listed school -> auto-accepted',
        buildInput: () =>
          createYouthApplicationFormInput({
            ...VTJ_MOCK_PROFILES.livesInHelsinki,
            social_security_number: create9thGraderSsn(),
            is_unlisted_school: false,
          }),
        expectedOutcome: 'accepted' as const,
      },
      {
        label: '9th grader in Helsinki at unlisted school -> auto-accepted',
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
          'upper secondary 1st year in Helsinki at listed school -> auto-accepted',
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
          'upper secondary 1st year in Helsinki at unlisted school -> auto-accepted',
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
          '9th grader outside Helsinki at listed school -> additional info required',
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
          '9th grader outside Helsinki at unlisted school -> additional info required',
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
          'upper secondary 1st year outside Helsinki at listed school -> additional info required',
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
          'upper secondary 1st year outside Helsinki at unlisted school -> additional info required',
        buildInput: () =>
          createYouthApplicationFormInput({
            ...VTJ_MOCK_PROFILES.livesOutsideHelsinki,
            social_security_number: createUpperSecondary1stYearSsn(),
            is_unlisted_school: true,
          }),
        expectedOutcome: 'additional_info' as const,
      },
    ];

    for (const scenario of eligibilityMatrix) {
      realBackendE2eTest(
        scenario.label,
        async ({
          page,
          youthFormPage,
          thankYouPage,
          notificationPage,
          additionalInfoPage,
          backendHandlerApi,
        }) => {
          const input = scenario.buildInput();
          await youthFormPage.submitApplication(input);
          await thankYouPage.expectThankYouLoaded('fi');
          const applicationId = await thankYouPage.clickActivationLink();

          if (scenario.expectedOutcome === 'accepted') {
            await page.waitForURL(/\/accepted\/?$/);
            await notificationPage.expectLoaded('accepted', 'fi');

            const persisted = await backendHandlerApi.getApplication(
              applicationId
            );
            expect(persisted.status).toBe(YouthApplicationStatus.ACCEPTED);
            expect(persisted.first_name).toBe(input.first_name);
            expect(persisted.last_name).toBe(input.last_name);
            expect(persisted.social_security_number).toBe(
              input.social_security_number
            );
            expect(persisted.postcode).toBe(input.postcode);
            expect(persisted.school).toBe(input.school);
            expect(persisted.is_unlisted_school).toBe(input.is_unlisted_school);
            expect(persisted.phone_number).toBe(input.phone_number);
            expect(persisted.email).toBe(input.email);
            expect(persisted.summer_voucher_serial_number).toBeTruthy();
          } else {
            await page.waitForURL(
              new RegExp(`/additional_info\\?id=${applicationId}$`)
            );
            await additionalInfoPage.expectFormLoaded('fi');

            const persisted = await backendHandlerApi.getApplication(
              applicationId
            );
            expect(persisted.status).toBe(
              YouthApplicationStatus.ADDITIONAL_INFORMATION_REQUESTED
            );
            expect(persisted.is_unlisted_school).toBe(input.is_unlisted_school);
          }
        }
      );
    }

    for (const age of [12, 99]) {
      realBackendE2eTest(
        `out-of-target-group age (${age}) requires additional info and persists reasons/description in API`,
        async ({
          page,
          youthFormPage,
          thankYouPage,
          additionalInfoPage,
          backendHandlerApi,
        }) => {
          const input = createYouthApplicationFormInput({
            ...VTJ_MOCK_PROFILES.livesInHelsinki,
            social_security_number: createSsnForAge(age),
          });
          const additionalInfo = createAdditionalInfoInput({
            additional_info_user_reasons: ['underage_or_overage'],
            additional_info_description: `Ikä ${age}, mutta kuulun vuosiluokan puolesta kohderyhmään.`,
          });

          await youthFormPage.submitApplication(input);
          await thankYouPage.expectThankYouLoaded('fi');
          const applicationId = await thankYouPage.clickActivationLink();
          await page.waitForURL(
            new RegExp(`/additional_info\\?id=${applicationId}$`)
          );
          await additionalInfoPage.submitAdditionalInfo(additionalInfo, 'fi');

          const persisted = await backendHandlerApi.getApplication(
            applicationId
          );
          expect(persisted.status).toBe(
            YouthApplicationStatus.ADDITIONAL_INFORMATION_PROVIDED
          );
          expect(persisted.additional_info_user_reasons).toEqual([
            'underage_or_overage',
          ]);
          expect(persisted.additional_info_description).toBe(
            additionalInfo.additional_info_description
          );
        }
      );
    }

    realBackendE2eTest(
      'non-activated application stays submitted in API and outside-Helsinki postcode mismatch is persisted in VTJ data',
      async ({
        youthFormPage,
        thankYouPage,
        additionalInfoPage,
        backendHandlerApi,
      }) => {
        // 1. Non-activated application remains in `submitted` status in API.
        const unactivatedApp = createAutoAcceptedApplicationInput();
        await youthFormPage.submitApplication(unactivatedApp);
        await thankYouPage.expectThankYouLoaded('fi');
        const unactivatedId = thankYouPage.getApplicationIdFromUrl();
        const persistedSubmitted = await backendHandlerApi.getApplication(
          unactivatedId
        );
        expect(persistedSubmitted.status).toBe(
          YouthApplicationStatus.SUBMITTED
        );

        // 2. Outside-Helsinki applicant with Helsinki postcode submits additional info ->
        // API persists submitted postcode alongside VTJ response.
        await thankYouPage.clickGoToFrontPage('fi');
        const mismatchApp = createAdditionalInfoApplicationInput({
          ...VTJ_MOCK_PROFILES.livesOutsideHelsinki,
          postcode: '00100',
        });
        await youthFormPage.submitApplication(mismatchApp);
        await thankYouPage.expectThankYouLoaded('fi');
        const mismatchId = await thankYouPage.clickActivationLink();

        const additionalInfo = createAdditionalInfoInput({
          additional_info_user_reasons: [
            'student_in_helsinki_but_not_resident',
            'other',
          ],
          additional_info_description: 'Postinumero poikkeaa VTJ-tiedosta.',
        });
        await additionalInfoPage.submitAdditionalInfo(additionalInfo, 'fi');

        const persistedMismatch = await backendHandlerApi.getApplication(
          mismatchId
        );
        expect(persistedMismatch.status).toBe(
          YouthApplicationStatus.ADDITIONAL_INFORMATION_PROVIDED
        );
        expect(persistedMismatch.postcode).toBe('00100');
        expect(persistedMismatch.additional_info_user_reasons).toEqual(
          expect.arrayContaining([
            'student_in_helsinki_but_not_resident',
            'other',
          ])
        );
        expect(persistedMismatch.additional_info_description).toBe(
          additionalInfo.additional_info_description
        );
        expect(persistedMismatch.encrypted_original_vtj_json).toBeTruthy();
      }
    );

    realBackendE2eTest(
      'handler API accept transitions additional-info-provided application to accepted',
      async ({
        youthFormPage,
        thankYouPage,
        additionalInfoPage,
        backendHandlerApi,
      }) => {
        await youthFormPage.submitApplication(
          createAdditionalInfoApplicationInput()
        );
        await thankYouPage.expectThankYouLoaded('fi');
        const applicationId = await thankYouPage.clickActivationLink();
        await additionalInfoPage.submitAdditionalInfo(
          createAdditionalInfoInput()
        );

        await backendHandlerApi.acceptApplication(applicationId);

        const persisted = await backendHandlerApi.getApplication(applicationId);
        expect(persisted.status).toBe(YouthApplicationStatus.ACCEPTED);
        expect(persisted.handled_at).toBeTruthy();
        expect(persisted.summer_voucher_serial_number).toBeTruthy();
      }
    );

    realBackendE2eTest(
      'handler API reject allows youth to re-submit with same SSN and same email and activate',
      async ({
        page,
        youthFormPage,
        thankYouPage,
        additionalInfoPage,
        notificationPage,
        backendHandlerApi,
      }) => {
        // 1. Reject and re-submit with same SSN
        const firstForSsn = createYouthApplicationFormInput({
          ...VTJ_MOCK_PROFILES.livesOutsideHelsinki,
          is_unlisted_school: true,
        });
        await youthFormPage.submitApplication(firstForSsn);
        await thankYouPage.expectThankYouLoaded('fi');
        const firstSsnId = await thankYouPage.clickActivationLink();
        await additionalInfoPage.submitAdditionalInfo(
          createAdditionalInfoInput()
        );

        await backendHandlerApi.rejectApplication(firstSsnId);
        const rejectedForSsn = await backendHandlerApi.getApplication(
          firstSsnId
        );
        expect(rejectedForSsn.status).toBe(YouthApplicationStatus.REJECTED);

        await youthFormPage.goto('fi');
        await youthFormPage.submitApplication(
          createAutoAcceptedApplicationInput({
            social_security_number: firstForSsn.social_security_number,
          })
        );
        await thankYouPage.expectThankYouLoaded('fi');
        const reappliedSsnId = await thankYouPage.clickActivationLink();
        await page.waitForURL(/\/accepted\/?$/);
        await notificationPage.expectLoaded('accepted', 'fi');
        const reappliedForSsn = await backendHandlerApi.getApplication(
          reappliedSsnId
        );
        expect(reappliedForSsn.status).toBe(YouthApplicationStatus.ACCEPTED);

        // 2. Reject and re-submit with same email
        await youthFormPage.goto('fi');
        const firstForEmail = createAdditionalInfoApplicationInput();
        await youthFormPage.submitApplication(firstForEmail);
        await thankYouPage.expectThankYouLoaded('fi');
        const firstEmailId = await thankYouPage.clickActivationLink();
        await additionalInfoPage.submitAdditionalInfo(
          createAdditionalInfoInput()
        );

        await backendHandlerApi.rejectApplication(firstEmailId);
        const rejectedForEmail = await backendHandlerApi.getApplication(
          firstEmailId
        );
        expect(rejectedForEmail.status).toBe(YouthApplicationStatus.REJECTED);

        await youthFormPage.goto('fi');
        await youthFormPage.submitApplication(
          createAutoAcceptedApplicationInput({
            email: firstForEmail.email,
          })
        );
        await thankYouPage.expectThankYouLoaded('fi');
        const reappliedEmailId = await thankYouPage.clickActivationLink();
        await page.waitForURL(/\/accepted\/?$/);
        await notificationPage.expectLoaded('accepted', 'fi');
        const reappliedForEmail = await backendHandlerApi.getApplication(
          reappliedEmailId
        );
        expect(reappliedForEmail.status).toBe(YouthApplicationStatus.ACCEPTED);
      }
    );

    realBackendE2eTest(
      'handles VTJ dead, not-found, timeout, typo fix, and force-submit flows',
      async ({
        page,
        youthFormPage,
        thankYouPage,
        notificationPage,
        additionalInfoPage,
        errorPage,
        backendHandlerApi,
      }) => {
        // VTJ dead -> inadmissible_data
        await youthFormPage.submitApplication(
          createYouthApplicationFormInput(VTJ_MOCK_PROFILES.isDead)
        );
        await page.waitForURL(/\/inadmissible_data\/?$/);
        await notificationPage.expectLoaded('inadmissibleData', 'fi');

        // VTJ not found -> inadmissible_data
        await notificationPage.clickGoToFrontPageButton(
          'inadmissibleData',
          'fi'
        );
        await youthFormPage.submitApplication(
          createYouthApplicationFormInput(VTJ_MOCK_PROFILES.vtjNotFound)
        );
        await page.waitForURL(/\/inadmissible_data\/?$/);
        await notificationPage.expectLoaded('inadmissibleData', 'fi');

        // VTJ timeout -> /500
        await notificationPage.clickGoToFrontPageButton(
          'inadmissibleData',
          'fi'
        );
        await youthFormPage.submitApplication(
          createYouthApplicationFormInput(VTJ_MOCK_PROFILES.vtjTimeout)
        );
        await page.waitForURL(/\/500\/?$/);
        await errorPage.expectServerErrorLoaded('fi');

        // VTJ different last name -> recheck -> fix last name -> auto-accepted
        await youthFormPage.goto('fi');
        await youthFormPage.submitApplication(
          createYouthApplicationFormInput(
            VTJ_MOCK_PROFILES.vtjDifferentLastName
          )
        );
        await youthFormPage.expectCheckNotificationVisible('fi');
        await youthFormPage.fillTextField(
          'last_name',
          VTJ_MOCK_PROFILES.livesInHelsinki.last_name
        );
        await youthFormPage.clickSend('fi');
        await thankYouPage.expectThankYouLoaded('fi');
        await thankYouPage.clickActivationLink();
        await notificationPage.expectLoaded('accepted', 'fi');

        // VTJ different last name -> click "send it anyway" -> additional info
        await youthFormPage.goto('fi');
        await youthFormPage.submitApplication(
          createYouthApplicationFormInput(
            VTJ_MOCK_PROFILES.vtjDifferentLastName
          )
        );
        await youthFormPage.expectCheckNotificationVisible('fi');
        await youthFormPage.clickForceSubmit('fi');
        await thankYouPage.expectThankYouLoaded('fi');
        const forcedId = await thankYouPage.clickActivationLink();
        await additionalInfoPage.submitAdditionalInfo(
          createAdditionalInfoInput({
            additional_info_user_reasons: ['personal_info_differs_from_vtj'],
          })
        );

        const persistedForced = await backendHandlerApi.getApplication(
          forcedId
        );
        expect(persistedForced.status).toBe(
          YouthApplicationStatus.ADDITIONAL_INFORMATION_PROVIDED
        );
        expect(persistedForced.additional_info_user_reasons).toEqual([
          'personal_info_differs_from_vtj',
        ]);
      }
    );

    realBackendE2eTest(
      'blocks duplicate email/SSN submissions and double activation on real backend',
      async ({ page, youthFormPage, thankYouPage, notificationPage }) => {
        // 1. Two unactivated submissions with same email -> inadmissible_data
        const duplicateEmailApp = createAutoAcceptedApplicationInput();
        await youthFormPage.submitApplication(duplicateEmailApp);
        await thankYouPage.expectThankYouLoaded('fi');
        await thankYouPage.clickGoToFrontPage('fi');
        await youthFormPage.submitApplication(
          createAutoAcceptedApplicationInput({ email: duplicateEmailApp.email })
        );
        await notificationPage.expectLoaded('inadmissibleData', 'fi');

        // 2. Activate application, then back-button re-activate -> already_activated;
        //    then re-submit with same email and same SSN -> inadmissible_data.
        await youthFormPage.goto('fi');
        const activeApp = createAutoAcceptedApplicationInput();
        await youthFormPage.submitApplication(activeApp);
        await thankYouPage.expectThankYouLoaded('fi');
        await thankYouPage.clickActivationLink();
        await notificationPage.expectLoaded('accepted', 'fi');

        await page.goBack();
        await thankYouPage.expectThankYouLoaded('fi');
        await thankYouPage.clickActivationLink();
        await notificationPage.expectLoaded('alreadyActivated', 'fi');

        await youthFormPage.goto('fi');
        await youthFormPage.submitApplication(
          createAutoAcceptedApplicationInput({ email: activeApp.email })
        );
        await notificationPage.expectLoaded('inadmissibleData', 'fi');

        await youthFormPage.goto('fi');
        await youthFormPage.submitApplication(
          createAutoAcceptedApplicationInput({
            social_security_number: activeApp.social_security_number,
          })
        );
        await notificationPage.expectLoaded('inadmissibleData', 'fi');

        // 3. Two apps with different emails, same SSN -> activate 2nd (accepted),
        //    then visit 1st thank-you URL and activate -> already_activated.
        await youthFormPage.goto('fi');
        const sharedSsnApp = createAutoAcceptedApplicationInput();
        await youthFormPage.submitApplication(sharedSsnApp);
        await thankYouPage.expectThankYouLoaded('fi');
        const firstThankYouUrl = page.url();

        await youthFormPage.goto('fi');
        await youthFormPage.submitApplication(
          createAutoAcceptedApplicationInput({
            social_security_number: sharedSsnApp.social_security_number,
          })
        );
        await thankYouPage.expectThankYouLoaded('fi');
        await thankYouPage.clickActivationLink();
        await notificationPage.expectLoaded('accepted', 'fi');

        await page.goto(firstThankYouUrl);
        await thankYouPage.expectThankYouLoaded('fi');
        await thankYouPage.clickActivationLink();
        await notificationPage.expectLoaded('alreadyActivated', 'fi');
      }
    );

    realBackendE2eTest(
      'preserves Swedish and English locales across submission and backend activation redirect',
      async ({
        page,
        headerNavigation,
        youthFormPage,
        thankYouPage,
        notificationPage,
        additionalInfoPage,
        backendHandlerApi,
      }) => {
        // Swedish auto-accepted flow
        await headerNavigation.changeLanguage('sv');
        await page.waitForURL(/\/sv\/?$/);
        await youthFormPage.submitApplication(
          createAutoAcceptedApplicationInput(),
          'sv'
        );
        await thankYouPage.expectThankYouLoaded('sv');
        const svId = await thankYouPage.clickActivationLink();
        await page.waitForURL(/\/sv\/accepted\/?$/);
        await notificationPage.expectLoaded('accepted', 'sv');
        const persistedSv = await backendHandlerApi.getApplication(svId);
        expect(persistedSv.language).toBe('sv');

        // English additional-info flow
        await youthFormPage.goto('en');
        await youthFormPage.submitApplication(
          createAdditionalInfoApplicationInput(),
          'en'
        );
        await thankYouPage.expectThankYouLoaded('en');
        const enId = await thankYouPage.clickActivationLink();
        await page.waitForURL(new RegExp(`/en/additional_info\\?id=${enId}$`));
        await additionalInfoPage.expectFormLoaded('en');
        const persistedEn = await backendHandlerApi.getApplication(enId);
        expect(persistedEn.language).toBe('en');
      }
    );

    realBackendE2eTest(
      'expires unactivated link after configured timeout and allows resubmitting the same application',
      async ({
        page,
        youthFormPage,
        thankYouPage,
        notificationPage,
        backendHandlerApi,
      }) => {
        const expirationSeconds = getActivationLinkExpirationSeconds();
        realBackendE2eTest.skip(
          expirationSeconds > MAX_REALTIME_EXPIRATION_WAIT_SECONDS,
          `Skipping real-time expiration test because NEXT_PUBLIC_ACTIVATION_LINK_EXPIRATION_SECONDS is ${expirationSeconds}s (> ${MAX_REALTIME_EXPIRATION_WAIT_SECONDS}s).`
        );
        realBackendE2eTest.setTimeout((expirationSeconds + 45) * 1000);

        const application = createAutoAcceptedApplicationInput();
        await youthFormPage.submitApplication(application);
        await thankYouPage.expectThankYouLoaded('fi');
        const expiredId = thankYouPage.getApplicationIdFromUrl();

        // Wait past the real backend expiration window.
        await page.waitForTimeout((expirationSeconds + 2) * 1000);
        await thankYouPage.clickActivationLink();
        await page.waitForURL(/\/expired\/?$/);
        await notificationPage.expectLoaded('expired', 'fi');

        const persistedExpired = await backendHandlerApi.getApplication(
          expiredId
        );
        expect(persistedExpired.status).toBe(YouthApplicationStatus.SUBMITTED);

        // Re-submit the exact same application and activate within window.
        await notificationPage.clickGoToFrontPageButton('expired', 'fi');
        await youthFormPage.submitApplication(application);
        await thankYouPage.expectThankYouLoaded('fi');
        const reappliedId = await thankYouPage.clickActivationLink();
        await page.waitForURL(/\/accepted\/?$/);
        await notificationPage.expectLoaded('accepted', 'fi');

        const persistedReapplied = await backendHandlerApi.getApplication(
          reappliedId
        );
        expect(persistedReapplied.status).toBe(YouthApplicationStatus.ACCEPTED);
      }
    );
  }
);
