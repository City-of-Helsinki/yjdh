import { expectNoWcagViolations } from '../common/accessibility/expectNoWcagViolations';
import { createSummerVoucherConfiguration } from '../common/factories/summerVoucherConfiguration';
import { expect, youthTest } from '../common/fixtures/youthTestFixtures';
import { mockSummerVoucherConfiguration } from '../common/mocks/youthApiMocks';

youthTest.describe('Navigation, localization, and configuration states', () => {
  youthTest(
    'switches between Finnish, Swedish, and English and reloads localized target groups',
    async ({ page, headerNavigation, youthFormPage }) => {
      const acceptLanguageHeaders: string[] = [];
      await mockSummerVoucherConfiguration(page, (lang, request) => {
        acceptLanguageHeaders.push(request.headers()['accept-language'] ?? '');
        return [createSummerVoucherConfiguration({ lang })];
      });

      await youthFormPage.goto('fi');
      await youthFormPage.expectLoaded('fi');
      await headerNavigation.expectAppTitleVisible('fi');
      await headerNavigation.expectFooterLinksVisible('fi');
      await expect(
        youthFormPage.form.getByText('9.-luokkalaiset')
      ).toBeVisible();
      await expectNoWcagViolations(page, 'Youth front page (FI)');

      await headerNavigation.changeLanguage('sv');
      await page.waitForURL(/\/sv\/?$/);
      await youthFormPage.expectLoaded('sv');
      await headerNavigation.expectAppTitleVisible('sv');
      await headerNavigation.expectFooterLinksVisible('sv');
      await expect(
        youthFormPage.form.getByText('Elever i årskurs 9')
      ).toBeVisible();
      await expectNoWcagViolations(page, 'Youth front page (SV)');

      await headerNavigation.changeLanguage('en');
      await page.waitForURL(/\/en\/?$/);
      await youthFormPage.expectLoaded('en');
      await headerNavigation.expectAppTitleVisible('en');
      await headerNavigation.expectFooterLinksVisible('en');
      await expect(youthFormPage.form.getByText('9th graders')).toBeVisible();
      await expectNoWcagViolations(page, 'Youth front page (EN)');

      await headerNavigation.changeLanguage('fi');
      await page.waitForURL((url) => url.pathname === '/');
      await youthFormPage.expectLoaded('fi');
      await headerNavigation.expectAppTitleVisible('fi');

      expect(acceptLanguageHeaders).toEqual(
        expect.arrayContaining(['fi', 'sv', 'en'])
      );
    }
  );

  youthTest(
    'shows application-not-open notice when no current-year configuration exists',
    async ({ page, youthFormPage }) => {
      await mockSummerVoucherConfiguration(page, [
        createSummerVoucherConfiguration({
          year: new Date().getFullYear() - 1,
        }),
      ]);

      await youthFormPage.goto();
      await youthFormPage.expectApplicationNotOpen('fi');
      await expectNoWcagViolations(page, 'Application not open page');
    }
  );

  youthTest(
    'shows target groups error notice when current-year configuration has no target groups',
    async ({ page, youthFormPage }) => {
      await mockSummerVoucherConfiguration(page, [
        createSummerVoucherConfiguration({
          target_groups: [],
        }),
      ]);

      await youthFormPage.goto();
      await youthFormPage.expectCoreLandmarksVisible();
      await expect(youthFormPage.form).toBeVisible();
      await youthFormPage.expectTargetGroupsError('fi');
      await expectNoWcagViolations(page, 'Youth form with targetGroupsError');
    }
  );

  youthTest(
    'renders 404 page for unknown routes with link back to front page',
    async ({ page, errorPage, youthFormPage }) => {
      await page.goto('/non-existent-route');
      await errorPage.expectNotFoundLoaded('fi');
      await expectNoWcagViolations(page, 'Youth 404 page');

      await errorPage.mainLandmark.getByRole('link').first().click();
      await youthFormPage.expectLoaded('fi');
    }
  );
});
