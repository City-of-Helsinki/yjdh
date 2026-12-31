import { expectNoWcagViolations } from '../common/accessibility/expectNoWcagViolations';
import { DEFAULT_COMPANY } from '../common/data/company';
import { DEFAULT_EMPLOYER_USER } from '../common/data/user';
import {
  employerTest,
  expect,
  noOrganisationTest,
  unauthenticatedTest,
} from '../common/fixtures/employerTestFixtures';
import {
  mockEmployerApplicationsApi,
  mockEmployerApplicationsListFailure,
} from '../common/mocks/employerApplicationApiMocks';
import { getEmployerFinnishText } from '../common/translations/employerFinnishText';

unauthenticatedTest.describe('Authentication and login page', () => {
  unauthenticatedTest(
    'redirects unauthenticated visitors from / to /login?sessionExpired=true',
    async ({ page, loginPage }) => {
      await page.goto('/');
      await page.waitForURL(/\/login\?sessionExpired=true/);
      await loginPage.expectLoaded();
      await loginPage.expectNotification(
        getEmployerFinnishText('loginPage.sessionExpiredLabel')
      );
      await expectNoWcagViolations(page, 'Login page (session expired)');
    }
  );

  unauthenticatedTest(
    'displays default info notification on /login',
    async ({ page, loginPage }) => {
      await loginPage.goto();
      await loginPage.expectLoaded();
      await loginPage.expectNotification(
        getEmployerFinnishText('loginPage.infoLabel')
      );
      await expectNoWcagViolations(page, 'Login page (default)');
    }
  );

  unauthenticatedTest(
    'displays logout notification and clears localStorage application keys on /login?logout=true',
    async ({ page, loginPage }) => {
      await page.goto('/login');
      await page.evaluate(() => {
        window.localStorage.setItem(
          'application',
          JSON.stringify({ draft: true })
        );
      });

      await loginPage.goto('?logout=true');
      await loginPage.expectLoaded();
      await loginPage.expectNotification(
        getEmployerFinnishText('loginPage.logoutMessageLabel')
      );

      await expect
        .poll(() =>
          page.evaluate(() => window.localStorage.getItem('application'))
        )
        .toBeNull();
    }
  );

  unauthenticatedTest(
    'displays error notification on /login?error=true',
    async ({ loginPage }) => {
      await loginPage.goto('?error=true');
      await loginPage.expectLoaded();
      await loginPage.expectNotification(
        getEmployerFinnishText('loginPage.errorLabel')
      );
    }
  );

  unauthenticatedTest(
    'switches UI language between fi, sv, and en in the header',
    async ({ page, headerNavigation, loginPage }) => {
      await loginPage.goto();
      await loginPage.expectLoaded();

      await headerNavigation.changeLanguage(/på svenska/i);
      await expect(page).toHaveURL(/\/sv\/login/);
      await expect(
        headerNavigation.headerLandmark.getByRole('link', {
          name: /sommarsedel/i,
        })
      ).toBeVisible();

      await headerNavigation.changeLanguage(/in english/i);
      await expect(page).toHaveURL(/\/en\/login/);
      await expect(
        headerNavigation.headerLandmark.getByRole('link', {
          name: /summer job voucher/i,
        })
      ).toBeVisible();

      await headerNavigation.changeLanguage(/suomeksi/i);
      await expect(page).toHaveURL(/\/(?:fi\/)?login/);
      await expect(
        headerNavigation.headerLandmark.getByRole('link', {
          name: new RegExp(getEmployerFinnishText('appName'), 'i'),
        })
      ).toBeVisible();
    }
  );
});

noOrganisationTest.describe('Organisation authorization', () => {
  noOrganisationTest(
    'redirects authenticated user without organisation to /no-organisation',
    async ({ page, noOrganisationPage }) => {
      await page.goto('/');
      await page.waitForURL(/\/no-organisation/);
      await noOrganisationPage.expectLoaded();
      await expectNoWcagViolations(page, 'No organisation page');
    }
  );
});

employerTest.describe('Authenticated shell and session expiration', () => {
  employerTest(
    'renders header user menu and footer landmarks',
    async ({ page, dashboardPage, headerNavigation }) => {
      await mockEmployerApplicationsApi(page, { initialApplications: [] });
      await dashboardPage.goto();
      await dashboardPage.expectLoaded();

      await headerNavigation.expectCoreLandmarksVisible();
      await headerNavigation.expectUserDisplayed(DEFAULT_EMPLOYER_USER.name);
      await headerNavigation.expectFooterLinksVisible();
      await expect(
        dashboardPage.mainLandmark.getByText(
          getEmployerFinnishText('dashboard.organisationName', {
            name: DEFAULT_COMPANY.name,
          })
        )
      ).toBeVisible();
    }
  );

  employerTest(
    'redirects authenticated user to /login?sessionExpired=true on 401 from applications API',
    async ({ page, loginPage }) => {
      await mockEmployerApplicationsListFailure(page, 401);
      await page.goto('/');
      await page.waitForURL(/\/login\?sessionExpired=true/);
      await loginPage.expectLoaded();
      await loginPage.expectNotification(
        getEmployerFinnishText('loginPage.sessionExpiredLabel')
      );
    }
  );
});
