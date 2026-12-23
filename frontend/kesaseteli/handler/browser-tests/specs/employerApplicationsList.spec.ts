import { expectNoWcagViolations } from '../common/accessibility/expectNoWcagViolations';
import {
  createEmployerApplication,
  createEmployerApplicationListItem,
  createEmployerCompany,
  createEmployerSummerVoucher,
} from '../common/data/employerApplicationFactories';
import { expect, handlerTest } from '../common/fixtures/handlerTestFixtures';
import {
  mockEmployerApplicationDetailBundle,
  mockEmployerApplicationsListEndpoint,
} from '../common/mocks/employerApplicationApiMocks';
import { getHandlerFinnishText } from '../common/translations/handlerFinnishText';

handlerTest.describe('Employer applications list', () => {
  handlerTest(
    'renders pending and processed tabs, filters, sorts, persists tab, and navigates to detail',
    async ({ page, applicationListPage, employerApplicationDetailPage }) => {
      const pendingApplication = createEmployerApplicationListItem({
        id: 'employer-pending-1',
        status: 'submitted' as ReturnType<
          typeof createEmployerApplicationListItem
        >['status'],
        company: { name: 'Alpha Oy', business_id: '1111111-1' },
        summer_vouchers: [
          {
            id: 'voucher-p1',
            employee_name: 'Anna Hakija',
            summer_voucher_serial_number: 'KS-PEND-001',
          },
        ],
      });
      const processedApplication = createEmployerApplicationListItem({
        id: 'employer-processed-1',
        status: 'accepted_for_payment' as ReturnType<
          typeof createEmployerApplicationListItem
        >['status'],
        company: { name: 'Beta Oy', business_id: '2222222-2' },
        summer_vouchers: [
          {
            id: 'voucher-pr1',
            employee_name: 'Mikko Hakija',
            summer_voucher_serial_number: 'KS-PROC-001',
          },
        ],
      });

      const recordedRequests: URL[] = [];
      await mockEmployerApplicationsListEndpoint(page, {
        pendingResults: [pendingApplication],
        processedResults: [processedApplication],
        onRequest: (url) => recordedRequests.push(url),
      });
      await mockEmployerApplicationDetailBundle(page, {
        application: createEmployerApplication({
          id: 'employer-pending-1',
          status: 'submitted' as ReturnType<
            typeof createEmployerApplication
          >['status'],
          assignee: null,
          company: createEmployerCompany({
            name: 'Alpha Oy',
            business_id: '1111111-1',
          }),
          summer_vouchers: [
            createEmployerSummerVoucher({
              id: 'voucher-p1',
              employee_name: 'Anna Hakija',
              summer_voucher_serial_number: 'KS-PEND-001',
            }),
          ],
        }),
      });

      const pendingTabLabel = getHandlerFinnishText(
        'applicationList.tabs.pending'
      );
      const processedTabLabel = getHandlerFinnishText(
        'applicationList.tabs.processed'
      );

      await applicationListPage.goto('/employer-applications');
      await applicationListPage.expectCoreLandmarksVisible();
      await applicationListPage.expectPageHeading(
        getHandlerFinnishText('header.employerApplicationsLabel')
      );
      await applicationListPage.expectTabCount(pendingTabLabel, 1);
      await applicationListPage.expectTabCount(processedTabLabel, 1);
      await applicationListPage.expectRowVisible('Alpha Oy');
      await expectNoWcagViolations(page, 'Employer applications list page');

      // Uncheck "Käsittelyssä" first, then check "Omassa käsittelyssäni" to verify
      // application_handling is automatically re-added to the status filter query.
      await applicationListPage.toggleStatusOption(
        getHandlerFinnishText(
          'applicationList.employer.status.application_handling'
        )
      );
      await applicationListPage.toggleAssignedToMeFilter();

      await expect
        .poll(() =>
          recordedRequests.some((url) => {
            const isAssignedToMe =
              url.searchParams.get('assigned_to_me') === 'true' ||
              url.searchParams.get('is_assigned_to_me') === 'true';
            const statuses = url.searchParams
              .getAll('status')
              .flatMap((value) => value.split(','));
            return isAssignedToMe && statuses.includes('application_handling');
          })
        )
        .toBe(true);

      // Sort by company name and confirm ordering query parameter is sent.
      await applicationListPage.sortByColumn(
        getHandlerFinnishText('applicationList.columns.companyName')
      );
      await expect
        .poll(() =>
          recordedRequests.some((url) =>
            (url.searchParams.get('ordering') ?? '').includes('company__name')
          )
        )
        .toBe(true);

      // Switch to Processed tab and verify persistence via sessionStorage on reload.
      await applicationListPage.selectTab(processedTabLabel);
      await applicationListPage.expectTabSelected(processedTabLabel);
      await applicationListPage.expectRowVisible('Beta Oy');

      await page.reload();
      await applicationListPage.expectTabSelected(processedTabLabel);

      // Switch back to Pending tab and open application detail page.
      await applicationListPage.selectTab(pendingTabLabel);
      await applicationListPage.openApplicationByLinkText('KS-PEND-001');
      await page.waitForURL(/\/employer-applications\/employer-pending-1$/);
      await employerApplicationDetailPage.expectLoaded();
    }
  );
});
