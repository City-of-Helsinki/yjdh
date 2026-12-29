import { YouthApplicationStatus } from 'kesaseteli-shared/constants/youth-application-status';

import { expectNoWcagViolations } from '../common/accessibility/expectNoWcagViolations';
import { createAdditionalInfoInput } from '../common/data/youthApplicationFactories';
import { expect, youthTest } from '../common/fixtures/youthTestFixtures';
import {
  buildBackendUrlPattern,
  fulfillCorsJsonResponse,
} from '../common/mocks/corsRouteHelper';
import {
  type SubmittedAdditionalInfoPayload,
  mockCreateAdditionalInfo,
  mockYouthApplicationStatus,
} from '../common/mocks/youthApiMocks';
import { getYouthText } from '../common/translations/youthText';

youthTest.describe('Additional info page', () => {
  const APPLICATION_ID = 'additional-info-app-1';

  youthTest(
    'validates empty submission, submits multiple reasons and description, and shows sent notification',
    async ({ page, additionalInfoPage }) => {
      const capturedPayloads: SubmittedAdditionalInfoPayload[] = [];
      let currentStatus =
        YouthApplicationStatus.ADDITIONAL_INFORMATION_REQUESTED;

      await page.route(
        buildBackendUrlPattern(
          `/v1/youthapplications/${APPLICATION_ID}/status/`
        ),
        async (route) => {
          await fulfillCorsJsonResponse(route, {
            status: 200,
            body: { status: currentStatus },
          });
        }
      );

      await mockCreateAdditionalInfo(page, APPLICATION_ID, {
        status: 201,
        onRequest: (payload) => {
          capturedPayloads.push(payload);
          currentStatus =
            YouthApplicationStatus.ADDITIONAL_INFORMATION_PROVIDED;
        },
      });

      await additionalInfoPage.goto(APPLICATION_ID, 'fi');
      await additionalInfoPage.expectFormLoaded('fi');
      await additionalInfoPage.expectNotification('confirmed', 'fi');
      await expectNoWcagViolations(page, 'Additional info form (initial)');

      // Empty submission shows required validation errors.
      await additionalInfoPage.clickSend('fi');
      await expect(
        additionalInfoPage.form
          .getByText(getYouthText('errors.required', { lang: 'fi' }))
          .first()
      ).toBeVisible();
      await expectNoWcagViolations(
        page,
        'Additional info form (validation errors)'
      );

      const input = createAdditionalInfoInput({
        additional_info_user_reasons: [
          'student_in_helsinki_but_not_resident',
          'unlisted_school',
        ],
        additional_info_description:
          'Käyn helsinkiläistä koulua vaikka asun Vantaalla.',
      });
      await additionalInfoPage.submitAdditionalInfo(input, 'fi');
      await expectNoWcagViolations(page, 'Additional info sent notification');

      expect(capturedPayloads).toHaveLength(1);
      expect(capturedPayloads[0]).toEqual({
        additional_info_user_reasons: [
          'unlisted_school',
          'student_in_helsinki_but_not_resident',
        ],
        additional_info_description:
          'Käyn helsinkiläistä koulua vaikka asun Vantaalla.',
        language: 'fi',
      });
    }
  );

  youthTest(
    'supports submitting additional info in English',
    async ({ page, additionalInfoPage }) => {
      const capturedPayloads: SubmittedAdditionalInfoPayload[] = [];
      let currentStatus =
        YouthApplicationStatus.ADDITIONAL_INFORMATION_REQUESTED;

      await page.route(
        buildBackendUrlPattern(
          `/v1/youthapplications/${APPLICATION_ID}/status/`
        ),
        async (route) => {
          await fulfillCorsJsonResponse(route, {
            status: 200,
            body: { status: currentStatus },
          });
        }
      );

      await mockCreateAdditionalInfo(page, APPLICATION_ID, {
        status: 201,
        onRequest: (payload) => {
          capturedPayloads.push(payload);
          currentStatus =
            YouthApplicationStatus.ADDITIONAL_INFORMATION_PROVIDED;
        },
      });

      await additionalInfoPage.goto(APPLICATION_ID, 'en');
      await additionalInfoPage.expectFormLoaded('en');
      await expectNoWcagViolations(page, 'Additional info form (EN)');

      await additionalInfoPage.submitAdditionalInfo(
        createAdditionalInfoInput({
          additional_info_user_reasons: ['moving_to_helsinki'],
          additional_info_description: 'Moving to Helsinki before June 1st.',
        }),
        'en'
      );

      expect(capturedPayloads[0]).toMatchObject({
        additional_info_user_reasons: ['moving_to_helsinki'],
        additional_info_description: 'Moving to Helsinki before June 1st.',
        language: 'en',
      });
    }
  );

  for (const status of [
    YouthApplicationStatus.ADDITIONAL_INFORMATION_PROVIDED,
    YouthApplicationStatus.ACCEPTED,
    YouthApplicationStatus.REJECTED,
  ]) {
    youthTest(
      `shows sent notification when status is "${status}"`,
      async ({ page, additionalInfoPage }) => {
        await mockYouthApplicationStatus(page, APPLICATION_ID, status);
        await additionalInfoPage.goto(APPLICATION_ID);
        await additionalInfoPage.expectNotification('sent', 'fi');
      }
    );
  }

  youthTest(
    'shows not-found alert when id query param is missing, status is submitted, or backend returns 404',
    async ({ page, additionalInfoPage }) => {
      await additionalInfoPage.goto();
      await additionalInfoPage.expectNotification('notFound', 'fi');
      await expectNoWcagViolations(page, 'Additional info not-found alert');

      await mockYouthApplicationStatus(
        page,
        'submitted-app',
        YouthApplicationStatus.SUBMITTED
      );
      await additionalInfoPage.goto('submitted-app');
      await additionalInfoPage.expectNotification('notFound', 'fi');

      await mockYouthApplicationStatus(page, 'missing-app', {
        statusCode: 404,
        body: { detail: 'Not found.' },
      });
      await additionalInfoPage.goto('missing-app');
      await additionalInfoPage.expectNotification('notFound', 'fi');
    }
  );

  youthTest(
    'redirects to /500 when status endpoint returns 500',
    async ({ page, additionalInfoPage, errorPage }) => {
      await mockYouthApplicationStatus(page, APPLICATION_ID, {
        statusCode: 500,
        body: { detail: 'Server error' },
      });
      await additionalInfoPage.goto(APPLICATION_ID);
      await page.waitForURL(/\/500\/?$/);
      await errorPage.expectServerErrorLoaded('fi');
    }
  );
});

youthTest.describe('Additional info unexpected 400 error toast', () => {
  youthTest.use({ allowUnexpectedErrorToasts: true });

  youthTest(
    'shows generic error toast when status endpoint returns 400',
    async ({ page, additionalInfoPage }) => {
      await mockYouthApplicationStatus(page, 'bad-request-app', {
        statusCode: 400,
        body: { detail: 'Bad request' },
      });
      await additionalInfoPage.goto('bad-request-app');
      await expect(
        page.getByText(getYouthText('error.generic.label', { lang: 'fi' }))
      ).toBeVisible({ timeout: 15_000 });
    }
  );
});
