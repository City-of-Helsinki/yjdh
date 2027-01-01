import {
  expect,
  realBackendE2eTest,
} from '../common/fixtures/youthTestFixtures';
import { getYouthFinnishText } from '../common/translations/youthText';

/**
 * Strictly read-only real-backend smoke suite (creates ZERO database records).
 *
 * What is REAL (not mocked):
 *   - Running Next.js Youth UI server (`YOUTH_URL`, default `https://localhost:3100`).
 *   - Real Chromium browser requests (no `page.route` network interception).
 *   - Real Django backend API (`NEXT_PUBLIC_BACKEND_URL`) reading current-year
 *     `SummerVoucherConfiguration` (`/v1/summer_voucher_configuration/`) and
 *     seeded schools (`/v1/schools/`) from PostgreSQL.
 *
 * What is MOCKED:
 *   - Nothing in Playwright. Works regardless of whether `NEXT_PUBLIC_MOCK_FLAG`
 *     is enabled or disabled on the backend.
 *
 * Required API / Environment Preconditions:
 *   - Youth UI running at `YOUTH_URL` and Django backend running at
 *     `NEXT_PUBLIC_BACKEND_URL`.
 *   - Active current-year `SummerVoucherConfiguration` (with at least one target
 *     group) and schools populated in the Django database.
 *
 * Expected API / Database End Result:
 *   - Zero records created or modified; all read endpoints respond `200 OK`.
 */
realBackendE2eTest.describe('Real-backend youth read-only smoke tests', () => {
  realBackendE2eTest(
    'loads front page with real schools and target groups, switches languages, and opens cookie settings',
    async ({
      page,
      headerNavigation,
      youthFormPage,
      acceptCookieBannerIfVisible,
    }) => {
      await youthFormPage.goto('fi');
      await acceptCookieBannerIfVisible();
      await youthFormPage.expectLoaded('fi');
      await headerNavigation.expectAppTitleVisible('fi');
      await headerNavigation.expectFooterLinksVisible('fi');

      // Verify language switching across all supported locales.
      await headerNavigation.changeLanguage('sv');
      await page.waitForURL(/\/sv\/?$/);
      await youthFormPage.expectLoaded('sv');
      await headerNavigation.expectAppTitleVisible('sv');

      await headerNavigation.changeLanguage('en');
      await page.waitForURL(/\/en\/?$/);
      await youthFormPage.expectLoaded('en');
      await headerNavigation.expectAppTitleVisible('en');

      await headerNavigation.changeLanguage('fi');
      await page.waitForURL((url) => url.pathname === '/');
      await youthFormPage.expectLoaded('fi');

      // Verify cookie settings page renders cleanly.
      await page.goto('/cookie-settings');
      await expect(
        page.getByRole('main').getByRole('region', {
          name: new RegExp(getYouthFinnishText('cookieSettings'), 'i'),
        })
      ).toBeVisible();
    }
  );
});
