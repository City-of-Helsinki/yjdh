import { expectNoWcagViolations } from '../common/accessibility/expectNoWcagViolations';
import {
  createDashboardStatsResponse,
  DEFAULT_HANDLER_USER,
} from '../common/data/userAndDashboardFactories';
import { handlerTest } from '../common/fixtures/handlerTestFixtures';
import { mockDashboardStatsResponse } from '../common/mocks/authApiMocks';

handlerTest.describe('Dashboard page', () => {
  handlerTest(
    'displays welcome heading, stats counts, and navigates to application lists',
    async ({ page, dashboardPage }) => {
      await mockDashboardStatsResponse(
        page,
        createDashboardStatsResponse({
          youth_applications: { pending: 6, processed: 14, raw_counts: {} },
          employer_applications: { pending: 5, processed: 12, raw_counts: {} },
        })
      );

      await dashboardPage.goto();
      await dashboardPage.expectCoreLandmarksVisible();
      await dashboardPage.expectWelcomeHeading(DEFAULT_HANDLER_USER.name);
      await dashboardPage.expectYouthApplicationCounts({
        pending: 6,
        processed: 14,
      });
      await dashboardPage.expectEmployerApplicationCounts({
        pending: 5,
        processed: 12,
      });
      await expectNoWcagViolations(page, 'Dashboard page');

      await dashboardPage.openYouthApplications();
      await page.waitForURL(/\/youth-applications$/);

      await dashboardPage.goto();
      await dashboardPage.openEmployerApplications();
      await page.waitForURL(/\/employer-applications$/);
    }
  );
});
