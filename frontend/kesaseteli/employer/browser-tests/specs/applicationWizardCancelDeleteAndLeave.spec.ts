import { EmployerApplicationStatus } from 'kesaseteli-shared/constants/employer-application-status';

import { FULL_WIZARD_FORM_DATA } from '../common/data/employerApplication';
import {
  createEmployerApplication,
  createSummerVoucher,
} from '../common/factories/employerApplication';
import { employerTest, expect } from '../common/fixtures/employerTestFixtures';
import { mockEmployerApplicationsApi } from '../common/mocks/employerApplicationApiMocks';

employerTest.describe(
  'Application wizard cancel, delete, and leave confirmation',
  () => {
    employerTest(
      'cancels wizard after confirmation, clears localStorage persistence, and resumes draft from dashboard',
      async ({
        page,
        dashboardPage,
        wizardShell,
        wizardStep1,
        confirmDialog,
      }) => {
        const draft = createEmployerApplication({
          id: 'draft-cancel',
          status: EmployerApplicationStatus.DRAFT,
          summer_vouchers: [createSummerVoucher({ id: 'v-cancel' })],
        });

        await mockEmployerApplicationsApi(page, {
          initialApplications: [draft],
        });

        await page.goto('/application?id=draft-cancel');
        await wizardStep1.expectLoaded();

        await page.evaluate(() => {
          window.localStorage.setItem(
            'application-draft-cancel',
            JSON.stringify({ stale: true })
          );
        });

        // Dismissing modal keeps user on wizard.
        await wizardShell.clickCancel();
        await confirmDialog.expectOpen();
        await confirmDialog.cancel();
        await confirmDialog.expectClosed();
        await expect(wizardStep1.heading).toBeVisible();

        // Confirming cancel clears draft localStorage and returns to dashboard.
        await wizardShell.clickCancel();
        await confirmDialog.expectOpen();
        await confirmDialog.confirmDiscard();

        await dashboardPage.expectLoaded();
        await expect
          .poll(() =>
            page.evaluate(() =>
              window.localStorage.getItem('application-draft-cancel')
            )
          )
          .toBeNull();

        await dashboardPage.clickEditApplication(
          FULL_WIZARD_FORM_DATA.employee_name
        );
        await page.waitForURL(/\/application\?id=draft-cancel/);
        await wizardStep1.expectLoaded();
        await expect(wizardStep1.contactPersonNameInput).toHaveValue(
          FULL_WIZARD_FORM_DATA.contact_person_name
        );
      }
    );

    employerTest(
      'deletes draft application from wizard and removes it from dashboard',
      async ({
        page,
        dashboardPage,
        wizardShell,
        wizardStep1,
        confirmDialog,
      }) => {
        const deletedIds: string[] = [];
        const draft = createEmployerApplication({
          id: 'draft-delete',
          status: EmployerApplicationStatus.DRAFT,
          summer_vouchers: [
            createSummerVoucher({
              id: 'v-delete',
              employee_name: 'Poistettava Nuori',
            }),
          ],
        });

        await mockEmployerApplicationsApi(page, {
          initialApplications: [draft],
          onDeleteRequest: (id) => deletedIds.push(id),
        });

        await page.goto('/application?id=draft-delete');
        await wizardStep1.expectLoaded();

        await wizardShell.clickDelete();
        await confirmDialog.expectOpen();
        await confirmDialog.confirmDelete();

        await page.waitForURL(
          (url) => url.pathname === '/' || url.pathname === '/fi'
        );
        await dashboardPage.expectLoaded();
        expect(deletedIds).toEqual(['draft-delete']);
        await expect(
          dashboardPage.getRowByEmployeeName('Poistettava Nuori')
        ).toHaveCount(0);
      }
    );

    employerTest.describe('Dirty form navigation warning', () => {
      employerTest.use({ allowAbortRouteChangeError: true });

      employerTest(
        'navigates away without warning when clean and warns when dirty',
        async ({
          page,
          dashboardPage,
          headerNavigation,
          wizardStep1,
          confirmDialog,
        }) => {
          const draft = createEmployerApplication({
            id: 'draft-leave',
            status: EmployerApplicationStatus.DRAFT,
            summer_vouchers: [createSummerVoucher({ id: 'v-leave' })],
          });

          await mockEmployerApplicationsApi(page, {
            initialApplications: [draft],
          });

          // Clean form: clicking app title navigates immediately with no dialog.
          await page.goto('/application?id=draft-leave');
          await wizardStep1.expectLoaded();
          await headerNavigation.clickAppTitle();
          await dashboardPage.expectLoaded();
          await confirmDialog.expectClosed();

          // Dirty form: clicking app title opens leave confirmation modal.
          await page.goto('/application?id=draft-leave');
          await wizardStep1.expectLoaded();
          await wizardStep1.contactPersonNameInput.fill('Muokattu Nimi');
          await headerNavigation.clickAppTitle();

          await confirmDialog.expectOpen();
          await confirmDialog.confirmDiscard();
          await dashboardPage.expectLoaded();
        }
      );
    });
  }
);
