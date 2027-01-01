import { expectNoWcagViolations } from '../common/accessibility/expectNoWcagViolations';
import { parseCookieConsentCookie } from '../common/fixtures/cookieConsentHelper';
import {
  expect,
  unauthenticatedTest,
} from '../common/fixtures/employerTestFixtures';

unauthenticatedTest.describe('Cookie consent banner overlay', () => {
  unauthenticatedTest.use({ preseedCookieConsent: false });

  unauthenticatedTest(
    'displays cookie banner when NEXT_PUBLIC_SHOW_COOKIE_BANNER=1 and persists acceptance',
    async ({ page, context, loginPage }) => {
      await loginPage.goto();
      await loginPage.expectLoaded();

      const acceptAllButton = page.getByRole('button', {
        name: /hyväksy kaikki evästeet/i,
      });
      await expect(acceptAllButton).toBeVisible();

      await expectNoWcagViolations(page, 'Login page with cookie banner');

      await acceptAllButton.click();
      await expect(acceptAllButton).toBeHidden();

      await expect
        .poll(async () => {
          const parsedCookie = await parseCookieConsentCookie(context);
          return Object.keys(parsedCookie?.groups ?? {}).sort();
        })
        .toEqual(['essential', 'shared', 'statistics']);

      await page.reload();
      await loginPage.expectLoaded();
      await expect(acceptAllButton).toBeHidden();
    }
  );
});

unauthenticatedTest.describe('Cookie consent settings page', () => {
  unauthenticatedTest(
    'displays employer required cookie groups and persists accepted consents',
    async ({ page, context }) => {
      await page.goto('/cookie-settings');

      const mainLandmark = page.getByRole('main');
      await expect(mainLandmark).toBeVisible();

      const cookieSettingsRegion = mainLandmark.getByRole('region', {
        name: /evästeasetukset/i,
      });
      await expect(cookieSettingsRegion).toBeVisible();

      await cookieSettingsRegion
        .getByRole('button', {
          name: /näytä evästeasetukset välttämättömät toiminnalliset evästeet/i,
        })
        .click();
      await expect(cookieSettingsRegion.getByText('sessionid')).toBeVisible();
      await expect(
        cookieSettingsRegion.getByText('yjdhcsrftoken')
      ).toBeVisible();
      await expect(
        cookieSettingsRegion.getByText('kesaseteli_saml_session')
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
