import { expectNoWcagViolations } from '../common/accessibility/expectNoWcagViolations';
import { parseCookieConsentCookie } from '../common/fixtures/cookieConsentHelper';
import {
  expect,
  unauthenticatedTest,
} from '../common/fixtures/handlerTestFixtures';

unauthenticatedTest.describe('Cookie consent settings', () => {
  unauthenticatedTest(
    'displays handler required cookie groups and persists accepted consents',
    async ({ page, context }) => {
      await page.goto('/cookie-settings');

      const mainLandmark = page.getByRole('main');
      await expect(mainLandmark).toBeVisible();

      const cookieSettingsRegion = mainLandmark.getByRole('region', {
        name: /evästeasetukset/i,
      });
      await expect(cookieSettingsRegion).toBeVisible();

      // Expand the essential cookies details section to verify sessionid and yjdhcsrftoken.
      await cookieSettingsRegion
        .getByRole('button', {
          name: /näytä evästeasetukset välttämättömät toiminnalliset evästeet/i,
        })
        .click();
      await expect(cookieSettingsRegion.getByText('sessionid')).toBeVisible();
      await expect(
        cookieSettingsRegion.getByText('yjdhcsrftoken')
      ).toBeVisible();

      await expectNoWcagViolations(page, 'Cookie settings page');

      await cookieSettingsRegion
        .getByRole('checkbox', { name: /tilastointi/i })
        .check();
      await cookieSettingsRegion
        .getByRole('button', { name: /hyväksy valitut evästeet/i })
        .click();

      await expect
        .poll(async () => {
          const parsedCookie = await parseCookieConsentCookie(context);
          return Object.keys(parsedCookie?.groups ?? {}).sort();
        })
        .toEqual(['essential', 'shared', 'statistics']);

      const storedConsent = await parseCookieConsentCookie(context);
      expect(storedConsent?.groups?.shared?.checksum).toBeTruthy();
      expect(storedConsent?.groups?.essential?.checksum).toBeTruthy();
      expect(storedConsent?.groups?.statistics?.checksum).toBeTruthy();

      await page.reload();
      // Wait for the client-only (ssr: false) CookieSettingsPage to remount so
      // the test finishes on the rendered page and confirms UI persistence too.
      await expect(cookieSettingsRegion).toBeVisible();
      await expect(
        cookieSettingsRegion.getByRole('checkbox', { name: /tilastointi/i })
      ).toBeChecked();
      const persistedConsent = await parseCookieConsentCookie(context);
      expect(Object.keys(persistedConsent?.groups ?? {}).sort()).toEqual([
        'essential',
        'shared',
        'statistics',
      ]);
    }
  );
});
