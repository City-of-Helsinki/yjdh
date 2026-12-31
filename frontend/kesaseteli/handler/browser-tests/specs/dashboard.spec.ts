import { expectNoWcagViolations } from '../common/accessibility/expectNoWcagViolations';
import { DEFAULT_HANDLER_USER } from '../common/data/users';
import { createDashboardStatsResponse } from '../common/factories/dashboard';
import { handlerTest } from '../common/fixtures/handlerTestFixtures';
import { mockDashboardStatsResponse } from '../common/mocks/authApiMocks';
import { mockEmployerApplicationsListEndpoint } from '../common/mocks/employerApplicationApiMocks';
import { mockYouthApplicationsListEndpoint } from '../common/mocks/youthApplicationApiMocks';
import { getHandlerFinnishText } from '../common/translations/handlerFinnishText';

handlerTest.describe('Dashboard page', () => {
  handlerTest(
    'displays welcome heading, stats counts, and navigates to application lists',
    async ({ page, dashboardPage, applicationListPage }) => {
      await mockDashboardStatsResponse(
        page,
        createDashboardStatsResponse({
          youth_applications: { pending: 6, processed: 14, raw_counts: {} },
          employer_applications: { pending: 5, processed: 12, raw_counts: {} },
        })
      );
      await mockYouthApplicationsListEndpoint(page);
      await mockEmployerApplicationsListEndpoint(page);

      const pendingTabLabel = getHandlerFinnishText(
        'applicationList.tabs.pending'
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
      await applicationListPage.expectPageHeading(
        getHandlerFinnishText('header.youthApplicationsLabel')
      );
      await applicationListPage.expectTabCount(pendingTabLabel, 0);

      await dashboardPage.goto();
      await dashboardPage.openEmployerApplications();
      await page.waitForURL(/\/employer-applications$/);
      await applicationListPage.expectPageHeading(
        getHandlerFinnishText('header.employerApplicationsLabel')
      );
      await applicationListPage.expectTabCount(pendingTabLabel, 0);
    }
  );
});
