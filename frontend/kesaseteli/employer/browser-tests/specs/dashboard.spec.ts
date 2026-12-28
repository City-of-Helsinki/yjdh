import { EmployerApplicationStatus } from 'kesaseteli-shared/constants/employer-application-status';

import { expectNoWcagViolations } from '../common/accessibility/expectNoWcagViolations';
import {
  createEmployerApplication,
  createSummerVoucher,
  getCurrentYear,
} from '../common/data/employerApplicationFactories';
import { employerTest, expect } from '../common/fixtures/employerTestFixtures';
import {
  mockEmployerApplicationsApi,
  mockEmployerApplicationsListFailure,
  mockEmployerExcelDownload,
} from '../common/mocks/employerApplicationApiMocks';
import { mockUnreadMessagesCounts } from '../common/mocks/externalMessagesApiMocks';
import { getEmployerFinnishText } from '../common/translations/employerFinnishText';

employerTest.describe('Employer dashboard', () => {
  employerTest(
    'displays applications across statuses, draft edit button only on drafts, and unread message badge',
    async ({ page, dashboardPage }) => {
      const applications = [
        createEmployerApplication({
          id: 'app-draft',
          status: EmployerApplicationStatus.DRAFT,
          summer_vouchers: [
            createSummerVoucher({
              id: 'v-draft',
              employee_name: 'Liisa Luonnos',
              summer_voucher_serial_number: 'KS-100001',
            }),
          ],
        }),
        createEmployerApplication({
          id: 'app-submitted',
          status: EmployerApplicationStatus.SUBMITTED,
          summer_vouchers: [
            createSummerVoucher({
              id: 'v-submitted',
              employee_name: 'Matti Lähetetty',
              summer_voucher_serial_number: 'KS-100002',
            }),
          ],
        }),
        createEmployerApplication({
          id: 'app-info',
          status: EmployerApplicationStatus.ADDITIONAL_INFORMATION_REQUESTED,
          summer_vouchers: [
            createSummerVoucher({
              id: 'v-info',
              employee_name: 'Aino Lisätieto',
              summer_voucher_serial_number: 'KS-100003',
            }),
          ],
        }),
        createEmployerApplication({
          id: 'app-paid',
          status: EmployerApplicationStatus.ACCEPTED_FOR_PAYMENT,
          summer_vouchers: [
            createSummerVoucher({
              id: 'v-paid',
              employee_name: 'Pekka Hyväksytty',
              summer_voucher_serial_number: 'KS-100004',
            }),
          ],
        }),
        createEmployerApplication({
          id: 'app-rejected',
          status: EmployerApplicationStatus.REJECTED,
          summer_vouchers: [
            createSummerVoucher({
              id: 'v-rejected',
              employee_name: 'Hanna Hylätty',
              summer_voucher_serial_number: 'KS-100005',
            }),
          ],
        }),
        createEmployerApplication({
          id: 'app-error',
          status: EmployerApplicationStatus.ERROR_IN_PAYMENT,
          summer_vouchers: [
            createSummerVoucher({
              id: 'v-error',
              employee_name: 'Ville Maksuvirhe',
              summer_voucher_serial_number: 'KS-100006',
            }),
          ],
        }),
      ];

      await mockEmployerApplicationsApi(page, {
        initialApplications: applications,
      });
      await mockUnreadMessagesCounts(page, { 'app-info': 3 });

      await dashboardPage.goto();
      await dashboardPage.expectLoaded();

      const draftRow = dashboardPage.getRowByEmployeeName('Liisa Luonnos');
      await expect(draftRow).toContainText(
        getEmployerFinnishText('applications.statuses.draft')
      );
      await expect(
        draftRow.getByRole('button', {
          name: new RegExp(
            getEmployerFinnishText('application.buttons.edit'),
            'i'
          ),
        })
      ).toBeVisible();

      const submittedRow =
        dashboardPage.getRowByEmployeeName('Matti Lähetetty');
      await expect(submittedRow).toContainText(
        getEmployerFinnishText('applications.statuses.submitted')
      );
      await expect(
        submittedRow.getByRole('button', {
          name: new RegExp(
            getEmployerFinnishText('application.buttons.edit'),
            'i'
          ),
        })
      ).toHaveCount(0);

      const infoRow = dashboardPage.getRowByEmployeeName('Aino Lisätieto');
      await expect(infoRow).toContainText('3');

      await expect(
        dashboardPage.getRowByEmployeeName('Pekka Hyväksytty')
      ).toContainText(
        getEmployerFinnishText('applications.statuses.accepted_for_payment')
      );
      await expect(
        dashboardPage.getRowByEmployeeName('Hanna Hylätty')
      ).toContainText(getEmployerFinnishText('applications.statuses.rejected'));
      await expect(
        dashboardPage.getRowByEmployeeName('Ville Maksuvirhe')
      ).toContainText(
        getEmployerFinnishText('applications.statuses.error_in_payment')
      );

      await expectNoWcagViolations(page, 'Employer dashboard (populated)');
    }
  );

  employerTest(
    'displays empty state message when no applications exist',
    async ({ page, dashboardPage }) => {
      await mockEmployerApplicationsApi(page, { initialApplications: [] });

      await dashboardPage.goto();
      await dashboardPage.expectLoaded();
      await expect(
        dashboardPage.applicationsTable.getByText(
          getEmployerFinnishText('dashboard.noApplications')
        )
      ).toBeVisible();
    }
  );

  employerTest(
    'filters applications by year and only_mine toggle',
    async ({ page, dashboardPage }) => {
      const currentYear = getCurrentYear();
      const previousYear = String(Number(currentYear) - 1);
      const paginatedListRequests: URLSearchParams[] = [];

      await mockEmployerApplicationsApi(page, {
        initialApplications: [
          createEmployerApplication({
            id: 'app-mine',
            is_mine: true,
            created_at: `${currentYear}-06-10T08:00:00Z`,
            summer_vouchers: [
              createSummerVoucher({
                id: 'v-mine',
                employee_name: 'Oma Nuori',
              }),
            ],
          }),
          createEmployerApplication({
            id: 'app-colleague',
            is_mine: false,
            created_at: `${currentYear}-06-11T08:00:00Z`,
            summer_vouchers: [
              createSummerVoucher({
                id: 'v-colleague',
                employee_name: 'Kollegan Nuori',
              }),
            ],
          }),
          createEmployerApplication({
            id: 'app-old-mine',
            is_mine: true,
            created_at: `${previousYear}-06-11T08:00:00Z`,
            summer_vouchers: [
              createSummerVoucher({
                id: 'v-old-mine',
                employee_name: 'Oma Viime Vuoden Nuori',
              }),
            ],
          }),
          createEmployerApplication({
            id: 'app-old-colleague',
            is_mine: false,
            created_at: `${previousYear}-06-12T08:00:00Z`,
            summer_vouchers: [
              createSummerVoucher({
                id: 'v-old-colleague',
                employee_name: 'Kollegan Viime Vuoden Nuori',
              }),
            ],
          }),
        ],
        onListRequest: (params) => {
          // Ignore the unpaginated draft-check request made by index.tsx.
          if (params.has('limit')) {
            paginatedListRequests.push(new URLSearchParams(params));
          }
        },
      });

      const getLatestQueryParams = (): {
        onlyMine: string | null;
        year: string | null;
      } => {
        const latest = paginatedListRequests.at(-1);
        return {
          onlyMine: latest?.get('only_mine') ?? null,
          year: latest?.get('created_at__year') ?? null,
        };
      };

      await dashboardPage.goto();
      await dashboardPage.expectLoaded();

      await expect
        .poll(getLatestQueryParams)
        .toEqual({ onlyMine: 'false', year: currentYear });
      await expect(
        dashboardPage.getRowByEmployeeName('Oma Nuori')
      ).toBeVisible();
      await expect(
        dashboardPage.getRowByEmployeeName('Kollegan Nuori')
      ).toBeVisible();
      await expect(
        dashboardPage.getRowByEmployeeName('Oma Viime Vuoden Nuori')
      ).toHaveCount(0);
      await expect(
        dashboardPage.getRowByEmployeeName('Kollegan Viime Vuoden Nuori')
      ).toHaveCount(0);

      await dashboardPage.toggleOnlyMine();
      await expect
        .poll(getLatestQueryParams)
        .toEqual({ onlyMine: 'true', year: currentYear });
      await expect(
        dashboardPage.getRowByEmployeeName('Oma Nuori')
      ).toBeVisible();
      await expect(
        dashboardPage.getRowByEmployeeName('Kollegan Nuori')
      ).toHaveCount(0);
      await expect(
        dashboardPage.getRowByEmployeeName('Oma Viime Vuoden Nuori')
      ).toHaveCount(0);
      await expect(
        dashboardPage.getRowByEmployeeName('Kollegan Viime Vuoden Nuori')
      ).toHaveCount(0);

      await dashboardPage.selectYearFilter(previousYear);
      await expect
        .poll(getLatestQueryParams)
        .toEqual({ onlyMine: 'true', year: previousYear });
      await expect(
        dashboardPage.getRowByEmployeeName('Oma Viime Vuoden Nuori')
      ).toBeVisible();
      await expect(dashboardPage.getRowByEmployeeName('Oma Nuori')).toHaveCount(
        0
      );
      await expect(
        dashboardPage.getRowByEmployeeName('Kollegan Nuori')
      ).toHaveCount(0);
      await expect(
        dashboardPage.getRowByEmployeeName('Kollegan Viime Vuoden Nuori')
      ).toHaveCount(0);

      await dashboardPage.selectYearFilter(
        getEmployerFinnishText('dashboard.filterBar.yearFilterAll')
      );
      await expect
        .poll(getLatestQueryParams)
        .toEqual({ onlyMine: 'true', year: null });
      await expect(
        dashboardPage.getRowByEmployeeName('Oma Nuori')
      ).toBeVisible();
      await expect(
        dashboardPage.getRowByEmployeeName('Oma Viime Vuoden Nuori')
      ).toBeVisible();
      await expect(
        dashboardPage.getRowByEmployeeName('Kollegan Nuori')
      ).toHaveCount(0);
      await expect(
        dashboardPage.getRowByEmployeeName('Kollegan Viime Vuoden Nuori')
      ).toHaveCount(0);

      await dashboardPage.toggleOnlyMine();
      await expect
        .poll(getLatestQueryParams)
        .toEqual({ onlyMine: 'false', year: null });
      await expect(
        dashboardPage.getRowByEmployeeName('Oma Nuori')
      ).toBeVisible();
      await expect(
        dashboardPage.getRowByEmployeeName('Kollegan Nuori')
      ).toBeVisible();
      await expect(
        dashboardPage.getRowByEmployeeName('Oma Viime Vuoden Nuori')
      ).toBeVisible();
      await expect(
        dashboardPage.getRowByEmployeeName('Kollegan Viime Vuoden Nuori')
      ).toBeVisible();
    }
  );

  employerTest(
    'paginates when more than 15 applications exist',
    async ({ page, dashboardPage }) => {
      const applications = Array.from({ length: 17 }, (_, index) =>
        createEmployerApplication({
          id: `app-${index + 1}`,
          summer_vouchers: [
            createSummerVoucher({
              id: `v-${index + 1}`,
              employee_name: `Nuori Numero ${index + 1}`,
              summer_voucher_serial_number: `KS-${200_000 + index}`,
            }),
          ],
        })
      );

      await mockEmployerApplicationsApi(page, {
        initialApplications: applications,
      });

      await dashboardPage.goto();
      await dashboardPage.expectLoaded();

      await expect(
        dashboardPage.applicationsTable.getByRole('link', {
          name: 'Nuori Numero 1',
          exact: true,
        })
      ).toBeVisible();
      await expect(
        dashboardPage.applicationsTable.getByRole('link', {
          name: 'Nuori Numero 16',
          exact: true,
        })
      ).toHaveCount(0);

      await dashboardPage.goToPage(2);
      await expect(
        dashboardPage.applicationsTable.getByRole('link', {
          name: 'Nuori Numero 16',
          exact: true,
        })
      ).toBeVisible();
      await expect(
        dashboardPage.applicationsTable.getByRole('link', {
          name: 'Nuori Numero 17',
          exact: true,
        })
      ).toBeVisible();
    }
  );

  employerTest(
    'creates a new draft when none exists, or resumes existing own draft without POSTing',
    async ({ page, dashboardPage, wizardShell }) => {
      let createCalls = 0;
      const store = await mockEmployerApplicationsApi(page, {
        initialApplications: [],
        onCreateRequest: () => {
          createCalls += 1;
        },
      });

      await dashboardPage.goto();
      await dashboardPage.expectLoaded();
      await dashboardPage.createNewApplicationButton.click();

      await page.waitForURL(/\/application\?id=draft-new-1/);
      await wizardShell.expectLoaded();
      expect(createCalls).toBe(1);

      // Existing draft exists now; clicking create new on dashboard should resume it directly.
      await dashboardPage.goto();
      await dashboardPage.expectLoaded();
      await dashboardPage.createNewApplicationButton.click();

      await page.waitForURL(/\/application\?id=draft-new-1/);
      await wizardShell.expectLoaded();
      expect(createCalls).toBe(1);
      expect(store.getById('draft-new-1')).toBeTruthy();
    }
  );

  employerTest(
    'triggers Excel download endpoint when clicking download button',
    async ({ page, dashboardPage }) => {
      let downloadedUrl = '';
      await mockEmployerApplicationsApi(page, { initialApplications: [] });
      await mockEmployerExcelDownload(page, (url) => {
        downloadedUrl = url;
      });

      await dashboardPage.goto();
      await dashboardPage.expectLoaded();

      await dashboardPage.downloadExcelButton.click();
      await expect
        .poll(() => downloadedUrl)
        .toContain('/excel-download/employer-applications/');
    }
  );

  employerTest(
    'renders ServerErrorPage when applications list returns 500',
    async ({ page }) => {
      await mockEmployerApplicationsListFailure(page, 500);

      await page.goto('/');
      // useApplicationsQuery uses retryDelay: 3000 with React Query's default retries.
      await expect(
        page.getByText(getEmployerFinnishText('errorPage.title'))
      ).toBeVisible({ timeout: 15_000 });
    }
  );

  employerTest.describe('Mobile viewport (390x844)', () => {
    employerTest.use({ viewport: { width: 390, height: 844 } });

    employerTest(
      'renders dashboard cleanly and passes WCAG on mobile viewport',
      async ({ page, dashboardPage }) => {
        await mockEmployerApplicationsApi(page, {
          initialApplications: [
            createEmployerApplication({
              id: 'app-mobile',
              status: EmployerApplicationStatus.DRAFT,
              summer_vouchers: [
                createSummerVoucher({
                  id: 'v-mobile',
                  employee_name: 'Mobiili Nuori',
                }),
              ],
            }),
          ],
        });

        await dashboardPage.goto();
        await dashboardPage.expectLoaded();
        await expect(
          dashboardPage.getRowByEmployeeName('Mobiili Nuori')
        ).toBeVisible();
        await expectNoWcagViolations(page, 'Employer dashboard (mobile)');
      }
    );
  });
});
