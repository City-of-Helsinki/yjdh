import { EmployerApplicationStatus } from 'kesaseteli-shared/constants/employer-application-status';

import {
  createEmployerApplication,
  createEmptySummerVoucher,
  createSummerVoucher,
} from '../common/data/employerApplicationFactories';
import { employerTest, expect } from '../common/fixtures/employerTestFixtures';
import {
  mockEmployerApplicationsApi,
  mockEmployerApplicationUpdateFailure,
} from '../common/mocks/employerApplicationApiMocks';
import {
  mockAttachmentsApi,
  mockFetchEmployeeData,
} from '../common/mocks/wizardApiMocks';
import { getEmployerFinnishText } from '../common/translations/employerFinnishText';

employerTest.describe('Application wizard validation and attachments', () => {
  employerTest(
    'shows error summary when submitting empty step 1 and disables fetch button until name and serial are entered',
    async ({ page, wizardShell, wizardStep1 }) => {
      const draft = createEmployerApplication({
        id: 'draft-validation',
        status: EmployerApplicationStatus.DRAFT,
        contact_person_name: '',
        contact_person_email: '',
        contact_person_phone_number: '',
        street_address: '',
        bank_account_number: '',
        summer_vouchers: [createEmptySummerVoucher('v-val')],
      });

      await mockEmployerApplicationsApi(page, { initialApplications: [draft] });

      await page.goto('/application?id=draft-validation');
      await wizardStep1.expectLoaded();

      await expect(wizardStep1.fetchEmployeeButton).toBeDisabled();
      await wizardStep1.employeeNameInput.fill('Iines');
      await expect(wizardStep1.fetchEmployeeButton).toBeDisabled();
      await wizardStep1.serialNumberInput.fill('KS-1');
      await expect(wizardStep1.fetchEmployeeButton).toBeEnabled();

      await wizardShell.clickSaveAndContinue();
      await expect(wizardStep1.errorSummary).toBeVisible();
      await expect(wizardStep1.heading).toBeVisible();
    }
  );

  employerTest(
    'blocks step 2 submission when terms and conditions checkbox is unchecked',
    async ({ page, wizardShell, wizardStep1, wizardStep2 }) => {
      const draft = createEmployerApplication({
        id: 'draft-terms',
        status: EmployerApplicationStatus.DRAFT,
        summer_vouchers: [createSummerVoucher({ id: 'v-terms' })],
      });

      await mockEmployerApplicationsApi(page, { initialApplications: [draft] });

      await page.goto('/application?id=draft-terms');
      await wizardStep1.expectLoaded();
      await wizardShell.clickSaveAndContinue();
      await wizardStep2.expectLoaded();

      await wizardShell.clickSendApplication();
      await expect(wizardStep2.termsCheckbox).toBeVisible();
      await expect(
        wizardStep2.mainLandmark.getByText(
          getEmployerFinnishText('application.form.errors.checkboxRequired')
        )
      ).toBeVisible();
      expect(page.url()).toContain('/application?id=draft-terms');
    }
  );

  employerTest(
    'uploads and removes attachments on step 1',
    async ({ page, wizardStep1 }) => {
      const draft = createEmployerApplication({
        id: 'draft-att',
        status: EmployerApplicationStatus.DRAFT,
        summer_vouchers: [createSummerVoucher({ id: 'v-att' })],
      });

      await mockEmployerApplicationsApi(page, { initialApplications: [draft] });
      await mockAttachmentsApi(page);

      await page.goto('/application?id=draft-att');
      await wizardStep1.expectLoaded();

      await expect(
        wizardStep1.mainLandmark.getByText('tyosopimus.pdf')
      ).toBeVisible();

      await wizardStep1.uploadAttachment(
        'employment_contract',
        'uusi-tyosopimus.pdf'
      );
      await expect(
        wizardStep1.mainLandmark.getByText('uusi-tyosopimus.pdf')
      ).toBeVisible();

      const removeButtons = wizardStep1.mainLandmark.getByRole('link', {
        name: /poista tiedosto/i,
      });
      await removeButtons.first().click();
      await expect(
        wizardStep1.mainLandmark.getByRole('link', {
          name: 'tyosopimus.pdf',
          exact: true,
        })
      ).toHaveCount(0);
    }
  );
});

employerTest.describe(
  'Application wizard API failure toasts and error handling',
  () => {
    employerTest.use({ allowUnexpectedErrorToasts: true });

    for (const scenario of [
      {
        name: 'youth application not accepted',
        status: 400,
        errorBody: { error_code: 'youth_application_not_accepted' },
        expectedMessageKey:
          'application.step1.employment_section.fetch_employment_not_accepted_error_message',
      },
      {
        name: 'summer voucher already used',
        status: 400,
        errorBody: { error_code: 'summer_voucher_already_used' },
        expectedMessageKey:
          'application.step1.employment_section.fetch_employment_already_used_error_message',
      },
      {
        name: 'employee not found (404)',
        status: 404,
        errorBody: { detail: 'Not found' },
        expectedMessageKey:
          'application.step1.employment_section.fetch_employment_not_found_error_message',
      },
    ]) {
      employerTest(
        `shows localized toast when fetch_employee_data fails: ${scenario.name}`,
        async ({ page, wizardStep1 }) => {
          const draft = createEmployerApplication({
            id: 'draft-fetch-err',
            status: EmployerApplicationStatus.DRAFT,
            summer_vouchers: [createEmptySummerVoucher('v-fetch-err')],
          });

          await mockEmployerApplicationsApi(page, {
            initialApplications: [draft],
          });
          await mockFetchEmployeeData(page, {
            status: scenario.status,
            errorBody: scenario.errorBody,
          });

          await page.goto('/application?id=draft-fetch-err');
          await wizardStep1.expectLoaded();
          await wizardStep1.fetchEmployee('Tuntematon Nuori', 'KS-999999');

          await expect(
            page.getByText(getEmployerFinnishText(scenario.expectedMessageKey))
          ).toBeVisible();
        }
      );
    }

    employerTest(
      'shows error toasts when attachment upload and removal fail',
      async ({ page, wizardStep1 }) => {
        const draft = createEmployerApplication({
          id: 'draft-att-err',
          status: EmployerApplicationStatus.DRAFT,
          summer_vouchers: [createSummerVoucher({ id: 'v-att-err' })],
        });

        await mockEmployerApplicationsApi(page, {
          initialApplications: [draft],
        });
        await mockAttachmentsApi(page, {
          uploadStatus: 500,
          deleteStatus: 500,
        });

        await page.goto('/application?id=draft-att-err');
        await wizardStep1.expectLoaded();

        const fileInput = wizardStep1.mainLandmark
          .locator('input[type="file"]')
          .first();
        await fileInput.setInputFiles({
          name: 'virheellinen.pdf',
          mimeType: 'application/pdf',
          buffer: Buffer.from('%PDF-1.4 fail'),
        });
        await expect(
          page.getByText(getEmployerFinnishText('upload.errorTitle'))
        ).toBeVisible();

        await wizardStep1.mainLandmark
          .getByRole('link', { name: /poista tiedosto/i })
          .first()
          .click();
        await expect(
          page.getByText(getEmployerFinnishText('delete.errorTitle'))
        ).toBeVisible();
      }
    );

    employerTest(
      'redirects to /500 when saving step 1 fails with 500',
      async ({ page, wizardShell, wizardStep1 }) => {
        const draft = createEmployerApplication({
          id: 'draft-save-500',
          status: EmployerApplicationStatus.DRAFT,
          summer_vouchers: [createSummerVoucher({ id: 'v-save-500' })],
        });

        await mockEmployerApplicationsApi(page, {
          initialApplications: [draft],
        });
        await mockEmployerApplicationUpdateFailure(page, 'draft-save-500', 500);

        await page.goto('/application?id=draft-save-500');
        await wizardStep1.expectLoaded();
        await wizardShell.clickSaveAndContinue();

        await page.waitForURL(/\/500/);
        await expect(
          page.getByText(getEmployerFinnishText('errorPage.title'))
        ).toBeVisible();
      }
    );

    employerTest(
      'redirects to /500 when submitting step 2 fails with 500',
      async ({ page, wizardShell, wizardStep1, wizardStep2 }) => {
        const draft = createEmployerApplication({
          id: 'draft-submit-500',
          status: EmployerApplicationStatus.DRAFT,
          summer_vouchers: [createSummerVoucher({ id: 'v-submit-500' })],
        });

        await mockEmployerApplicationsApi(page, {
          initialApplications: [draft],
        });

        await page.goto('/application?id=draft-submit-500');
        await wizardStep1.expectLoaded();
        await wizardShell.clickSaveAndContinue();
        await wizardStep2.expectLoaded();

        // Fail only the final submit PUT after step 1 save succeeds.
        await mockEmployerApplicationUpdateFailure(
          page,
          'draft-submit-500',
          500
        );

        await wizardStep2.acceptTermsAndConditions();
        await wizardShell.clickSendApplication();

        await page.waitForURL(/\/500/);
        await expect(
          page.getByText(getEmployerFinnishText('errorPage.title'))
        ).toBeVisible();
      }
    );
  }
);
