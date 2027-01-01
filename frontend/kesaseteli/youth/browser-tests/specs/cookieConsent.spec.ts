import { expectNoWcagViolations } from '../common/accessibility/expectNoWcagViolations';
import { parseCookieConsentCookie } from '../common/fixtures/cookieConsentHelper';
import { expect, youthTest } from '../common/fixtures/youthTestFixtures';

youthTest.describe('Cookie consent banner overlay', () => {
  youthTest.use({ preseedCookieConsent: false });

  youthTest(
    'displays cookie banner when NEXT_PUBLIC_SHOW_COOKIE_BANNER=1 and persists acceptance',
    async ({ page, context, youthFormPage }) => {
      await youthFormPage.goto();
      await youthFormPage.expectLoaded();

      const acceptAllButton = page.getByRole('button', {
        name: /hyväksy kaikki evästeet/i,
      });
      await expect(acceptAllButton).toBeVisible();

      await expectNoWcagViolations(
        page,
        'Youth front page with cookie consent banner'
      );

      await acceptAllButton.click();
      await expect(acceptAllButton).toBeHidden();

      await expect
        .poll(async () => {
          const parsedCookie = await parseCookieConsentCookie(context);
          return Object.keys(parsedCookie?.groups ?? {}).sort();
        })
        .toEqual(['shared', 'statistics']);

      await page.reload();
      await youthFormPage.expectLoaded();
      await expect(acceptAllButton).toBeHidden();
    }
  );
});

youthTest.describe('Cookie consent settings page', () => {
  youthTest(
    'displays youth required cookie group and persists selected consents',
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
          name: /näytä evästeasetukset yhteiset evästeet/i,
        })
        .click();
      await expect(
        cookieSettingsRegion.getByText('helfi-cookie-consents')
      ).toBeVisible();

      await expectNoWcagViolations(page, 'Youth cookie settings page');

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
        .toEqual(['shared', 'statistics']);

      const storedConsent = await parseCookieConsentCookie(context);
      expect(storedConsent?.groups?.shared?.checksum).toBeTruthy();
      expect(storedConsent?.groups?.statistics?.checksum).toBeTruthy();

      await page.reload();
      await expect(cookieSettingsRegion).toBeVisible();
      await expect(
        cookieSettingsRegion.getByRole('checkbox', { name: /tilastointi/i })
      ).toBeChecked();
      const persistedConsent = await parseCookieConsentCookie(context);
      expect(Object.keys(persistedConsent?.groups ?? {}).sort()).toEqual([
        'shared',
        'statistics',
      ]);
    }
  );
});
