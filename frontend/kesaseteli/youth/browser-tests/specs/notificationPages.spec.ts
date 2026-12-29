import { expectNoWcagViolations } from '../common/accessibility/expectNoWcagViolations';
import { expect, youthTest } from '../common/fixtures/youthTestFixtures';
import type { YouthNotificationPageType } from '../common/page-models/NotificationPageModel';

youthTest.describe('Youth notification and error pages', () => {
  const notificationRoutes: Array<{
    path: string;
    type: YouthNotificationPageType;
    hasFrontPageButton: boolean;
  }> = [
    { path: '/thankyou', type: 'thankyou', hasFrontPageButton: true },
    { path: '/accepted', type: 'accepted', hasFrontPageButton: false },
    { path: '/activated', type: 'activated', hasFrontPageButton: false },
    {
      path: '/already_activated',
      type: 'alreadyActivated',
      hasFrontPageButton: false,
    },
    {
      path: '/already_assigned',
      type: 'alreadyAssigned',
      hasFrontPageButton: false,
    },
    { path: '/email_in_use', type: 'emailInUse', hasFrontPageButton: true },
    { path: '/expired', type: 'expired', hasFrontPageButton: true },
    {
      path: '/inadmissible_data',
      type: 'inadmissibleData',
      hasFrontPageButton: true,
    },
  ];

  for (const route of notificationRoutes) {
    youthTest(
      `renders ${route.path} without WCAG 2.2 AA violations`,
      async ({ page, notificationPage, youthFormPage }) => {
        await page.goto(route.path);
        await notificationPage.expectLoaded(route.type, 'fi');

        // Production-like /thankyou (without ?id) must not show the mock AKTIVOI link.
        if (route.path === '/thankyou') {
          await expect(page.getByTestId('activate')).toHaveCount(0);
        }

        await expectNoWcagViolations(
          page,
          `Notification page ${route.path} (FI)`
        );

        if (route.hasFrontPageButton) {
          await notificationPage.clickGoToFrontPageButton(route.type, 'fi');
          await youthFormPage.expectLoaded('fi');
        }
      }
    );
  }

  youthTest(
    'renders /500 server error page without WCAG 2.2 AA violations',
    async ({ page, errorPage }) => {
      await page.goto('/500');
      await errorPage.expectServerErrorLoaded('fi');
      await expectNoWcagViolations(page, 'Server error page (/500)');
    }
  );
});
