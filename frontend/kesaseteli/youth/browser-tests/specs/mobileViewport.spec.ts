import type { Page } from '@playwright/test';

import { expectNoWcagViolations } from '../common/accessibility/expectNoWcagViolations';
import { VTJ_MOCK_PROFILES } from '../common/data/vtjProfiles';
import {
  createAdditionalInfoInput,
  createAutoAcceptedApplicationInput,
  createYouthApplicationFormInput,
} from '../common/factories/youthApplication';
import { expect, youthTest } from '../common/fixtures/youthTestFixtures';
import { createStatefulYouthApplicationApiMock } from '../common/mocks/youthApiMocks';

const expectNoHorizontalOverflow = async (page: Page): Promise<void> => {
  const overflowPx = await page.evaluate(
    () => document.documentElement.scrollWidth - window.innerWidth
  );
  expect(overflowPx).toBeLessThanOrEqual(2);
};

youthTest.describe(
  'Mobile viewport (390x844) core flows and accessibility',
  () => {
    youthTest.use({ viewport: { width: 390, height: 844 } });

    youthTest(
      'supports mobile header language switching, form submission, and activation without overflow or WCAG violations',
      async ({
        page,
        headerNavigation,
        youthFormPage,
        thankYouPage,
        notificationPage,
      }) => {
        await createStatefulYouthApplicationApiMock(page);

        await youthFormPage.goto('fi');
        await youthFormPage.expectLoaded('fi');
        await expectNoHorizontalOverflow(page);
        await expectNoWcagViolations(page, 'Youth front page (mobile 390x844)');

        await headerNavigation.changeLanguage('en');
        await page.waitForURL(/\/en\/?$/);
        await youthFormPage.expectLoaded('en');
        await expectNoHorizontalOverflow(page);

        await headerNavigation.changeLanguage('fi');
        await page.waitForURL((url) => url.pathname === '/');
        await youthFormPage.expectLoaded('fi');

        await youthFormPage.submitApplication(
          createAutoAcceptedApplicationInput()
        );
        await thankYouPage.expectThankYouLoaded('fi');
        await expectNoHorizontalOverflow(page);
        await expectNoWcagViolations(page, 'Thank-you page (mobile 390x844)');

        await thankYouPage.clickActivationLink();
        await notificationPage.expectLoaded('accepted', 'fi');
        await expectNoHorizontalOverflow(page);
      }
    );

    youthTest(
      'supports unlisted school and additional info submission on mobile viewport without overflow or WCAG violations',
      async ({ page, youthFormPage, thankYouPage, additionalInfoPage }) => {
        await createStatefulYouthApplicationApiMock(page);

        await youthFormPage.goto('fi');
        await youthFormPage.submitApplication(
          createYouthApplicationFormInput({
            ...VTJ_MOCK_PROFILES.livesOutsideHelsinki,
            is_unlisted_school: true,
          })
        );
        await thankYouPage.expectThankYouLoaded('fi');
        await thankYouPage.clickActivationLink();

        await additionalInfoPage.expectFormLoaded('fi');
        await expectNoHorizontalOverflow(page);
        await expectNoWcagViolations(
          page,
          'Additional info form (mobile 390x844)'
        );

        await additionalInfoPage.submitAdditionalInfo(
          createAdditionalInfoInput({
            additional_info_user_reasons: [
              'student_in_helsinki_but_not_resident',
            ],
          })
        );
        await expectNoHorizontalOverflow(page);
        await expectNoWcagViolations(
          page,
          'Additional info sent notification (mobile 390x844)'
        );
      }
    );
  }
);
