import {
  expect,
  realBackendE2eTest,
} from '../common/fixtures/employerTestFixtures';
import { getEmployerFinnishText } from '../common/translations/employerFinnishText';

/**
 * Strictly read-only real-backend smoke suite.
 *
 * Prerequisites:
 *   - Local Employer UI + Django backend running with `NEXT_PUBLIC_MOCK_FLAG=True`
 *     at `EMPLOYER_URL` (defaults to `https://localhost:3000`).
 */
realBackendE2eTest.describe('Real-backend employer smoke tests', () => {
  realBackendE2eTest(
    'verifies dashboard, application detail (if present), and cookie settings',
    async ({
      page,
      loginPage,
      dashboardPage,
      applicationDetailPage,
      acceptCookieBannerIfVisible,
    }) => {
      await dashboardPage.goto();

      // If the session is not yet authenticated, perform the mock login flow.
      if (page.url().includes('/login')) {
        await loginPage.expectLoaded();
        await loginPage.clickLoginButton();
        await page.waitForURL((url) => !url.pathname.startsWith('/login'), {
          timeout: 30_000,
        });
      }

      await acceptCookieBannerIfVisible();
      await dashboardPage.expectLoaded();
      await dashboardPage.expectCoreLandmarksVisible();

      const firstApplicationLink = dashboardPage.applicationsTable
        .getByRole('link')
        .first();
      if (await firstApplicationLink.isVisible({ timeout: 2000 }).catch(() => false)) {
        await firstApplicationLink.click();
        await page.waitForURL(/\/applications\/.+/);
        await applicationDetailPage.expectLoaded();
        await applicationDetailPage.expectCoreSectionsVisible();
      }

      await page.goto('/cookie-settings');
      await expect(
        page.getByRole('main').getByRole('region', {
          name: new RegExp(getEmployerFinnishText('cookieSettings'), 'i'),
        })
      ).toBeVisible();
    }
  );
});
