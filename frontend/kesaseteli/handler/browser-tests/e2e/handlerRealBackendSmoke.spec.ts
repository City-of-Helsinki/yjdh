import {
  expect,
  realBackendE2eTest,
} from '../common/fixtures/handlerTestFixtures';
import { getHandlerFinnishText } from '../common/translations/handlerFinnishText';

/**
 * Non-destructive real-backend smoke suite.
 *
 * Prerequisites:
 *   - Local Handler UI + Django backend running with `NEXT_PUBLIC_MOCK_FLAG=True`
 *     and `NEXT_PUBLIC_ENABLE_HANDLER_NEW_BETA_UI=true`.
 *   - Sample applications seeded via:
 *     `python manage.py create_sample_applications --preset all --with-attachments`
 */
realBackendE2eTest.describe('Real-backend handler smoke tests', () => {
  realBackendE2eTest(
    'authenticates with mock ADFS and verifies core dashboard, lists, details, and payment approval views',
    async ({
      page,
      authenticateWithMockAdfs,
      dashboardPage,
      applicationListPage,
      employerApplicationDetailPage,
      youthApplicationDetailPage,
    }) => {
      await authenticateWithMockAdfs();

      // Dashboard loads real stats (no placeholder dashes).
      await dashboardPage.goto();
      await dashboardPage.expectCoreLandmarksVisible();
      await expect(
        dashboardPage.mainLandmark.getByRole('heading', { level: 1 })
      ).toBeVisible();
      await expect(dashboardPage.mainLandmark.getByText('—')).toHaveCount(0);

      // Employer applications list & detail.
      const pendingTabLabel = getHandlerFinnishText(
        'applicationList.tabs.pending'
      );
      const processedTabLabel = getHandlerFinnishText(
        'applicationList.tabs.processed'
      );
      const paymentErrorsTabLabel = getHandlerFinnishText(
        'applicationList.tabs.paymentErrors'
      );

      await applicationListPage.goto('/employer-applications');
      await applicationListPage.expectPageHeading(
        getHandlerFinnishText('header.employerApplicationsLabel')
      );
      await expect(applicationListPage.getTab(pendingTabLabel)).toBeVisible();
      await expect(applicationListPage.getTab(processedTabLabel)).toBeVisible();
      const firstEmployerLink = applicationListPage.applicationsTable
        .getByRole('link')
        .first();
      await expect(firstEmployerLink).toBeVisible();
      await firstEmployerLink.click();
      await page.waitForURL(/\/employer-applications\/.+/);
      await employerApplicationDetailPage.expectLoaded();
      await employerApplicationDetailPage.expectAllCoreSectionsVisible();

      // Youth applications list & detail.
      await applicationListPage.goto('/youth-applications');
      await applicationListPage.expectPageHeading(
        getHandlerFinnishText('header.youthApplicationsLabel')
      );
      const firstYouthLink = applicationListPage.applicationsTable
        .getByRole('link')
        .first();
      await expect(firstYouthLink).toBeVisible();
      await firstYouthLink.click();
      await page.waitForURL(/\/youth-applications\/.+/);
      await youthApplicationDetailPage.expectLoaded();
      await youthApplicationDetailPage.expectCoreSectionsVisible();

      // Payment approval 3-tab view (mock user receives isApprover: true).
      await applicationListPage.goto('/payment-approval');
      await applicationListPage.expectPageHeading(
        getHandlerFinnishText('header.approverApplicationsLabel')
      );
      await expect(applicationListPage.getTab(pendingTabLabel)).toBeVisible();
      await expect(applicationListPage.getTab(processedTabLabel)).toBeVisible();
      await expect(
        applicationListPage.getTab(paymentErrorsTabLabel)
      ).toBeVisible();
    }
  );
});
