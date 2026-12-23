import { expectNoWcagViolations } from '../common/accessibility/expectNoWcagViolations';
import {
  createDashboardStatsResponse,
  DEFAULT_APPROVER_USER,
  DEFAULT_HANDLER_USER,
} from '../common/data/userAndDashboardFactories';
import {
  approverTest,
  expect,
  handlerTest,
  unauthenticatedTest,
} from '../common/fixtures/handlerTestFixtures';
import {
  mockCurrentUserRoleLookupFailure,
  mockDashboardStatsResponse,
} from '../common/mocks/authApiMocks';
import { getHandlerFinnishText } from '../common/translations/handlerFinnishText';

unauthenticatedTest.describe('Unauthenticated access and login page', () => {
  unauthenticatedTest(
    'shows session expired notification on /login?sessionExpired=true',
    async ({ page, loginPage }) => {
      await loginPage.goto('?sessionExpired=true');
      await loginPage.expectLoaded();
      await loginPage.expectSessionExpiredNotification();
      await expectNoWcagViolations(page, 'Login page (sessionExpired)');
    }
  );

  unauthenticatedTest(
    'shows default, logout, and error notifications on /login',
    async ({ loginPage }) => {
      await loginPage.goto();
      await loginPage.expectLoaded();
      await loginPage.expectDefaultInfoNotification();

      await loginPage.goto('?logout=1');
      await loginPage.expectLoaded();
      await loginPage.expectLogoutNotification();

      await loginPage.goto('?error=1');
      await loginPage.expectLoaded();
      await loginPage.expectErrorNotification();
    }
  );
});

handlerTest.describe('Standard handler navigation and authorization', () => {
  handlerTest(
    'hides payment approval navigation link for non-approver handler',
    async ({ page, headerNavigation, dashboardPage }) => {
      await mockDashboardStatsResponse(page, createDashboardStatsResponse());
      await dashboardPage.goto();
      await headerNavigation.expectNavigationLinks({
        includePaymentApproval: false,
      });
      await headerNavigation.expectAuthenticatedUserName(
        DEFAULT_HANDLER_USER.name
      );
    }
  );

  handlerTest(
    'redirects non-approver handler from /payment-approval to /403',
    async ({ page }) => {
      await page.goto('/payment-approval');
      await page.waitForURL(/\/403$/);
      await expect(
        page
          .getByRole('main')
          .getByText(getHandlerFinnishText('403Page.forbiddenPageLabel'))
      ).toBeVisible();
    }
  );

  handlerTest.fixme(
    'renders retryable error page instead of /403 when role lookup fails with 500',
    async ({ page }) => {
      // REAL APP BUG caught by Playwright: when `GET /v1/users/me/` returns 500,
      // `UserProvider` (`UserContext.tsx`) and `PaymentApprovalIndex` repeatedly
      // mount/unmount around `useIsApprover` (`currentUserQuery.isLoading`),
      // triggering an infinite refetch loop against `/v1/users/me/` and leaving
      // the page stuck on `PageLoadingSpinner` instead of rendering `ErrorPage`.
      // Re-enable once `useIsApprover` / `useCurrentUserQuery` stops looping on 500.
      await mockCurrentUserRoleLookupFailure(page);
      await page.goto('/payment-approval');

      // create-query-client.ts retries 5xx 3 times (~7s backoff) in production mode.
      await expect(
        page
          .getByRole('main')
          .getByText(getHandlerFinnishText('errorPage.title'))
      ).toBeVisible({ timeout: 15_000 });
      await expect(
        page.getByRole('button', {
          name: getHandlerFinnishText('errorPage.retry'),
        })
      ).toBeVisible();
      expect(page.url()).not.toContain('/403');
    }
  );
});

approverTest.describe('Approver navigation', () => {
  approverTest(
    'shows payment approval navigation link for approver user',
    async ({ page, headerNavigation, dashboardPage }) => {
      await mockDashboardStatsResponse(page, createDashboardStatsResponse());
      await dashboardPage.goto();
      await headerNavigation.expectNavigationLinks({
        includePaymentApproval: true,
      });
      await headerNavigation.expectAuthenticatedUserName(
        DEFAULT_APPROVER_USER.name
      );
    }
  );
});
