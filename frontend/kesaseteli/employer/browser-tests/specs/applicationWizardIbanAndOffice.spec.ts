import { EmployerApplicationStatus } from 'kesaseteli-shared/constants/employer-application-status';

import {
  FOREIGN_IBAN_DATA,
  FULL_WIZARD_FORM_DATA,
} from '../common/data/employerApplication';
import {
  createEmployerApplication,
  createSummerVoucher,
} from '../common/factories/employerApplication';
import { employerTest, expect } from '../common/fixtures/employerTestFixtures';
import { mockOfficesResponse } from '../common/mocks/authApiMocks';
import { mockEmployerApplicationsApi } from '../common/mocks/employerApplicationApiMocks';
import { mockAttachmentsApi } from '../common/mocks/wizardApiMocks';
import { getEmployerFinnishText } from '../common/translations/employerFinnishText';

employerTest.describe('Application wizard IBAN and office handling', () => {
  employerTest(
    'validates invalid IBAN and shows/clears foreign IBAN fields dynamically',
    async ({ page, wizardShell, wizardStep1, wizardStep2, thankYouPage }) => {
      const draft = createEmployerApplication({
        id: 'draft-iban',
        status: EmployerApplicationStatus.DRAFT,
        summer_vouchers: [createSummerVoucher({ id: 'v-iban' })],
      });

      await mockEmployerApplicationsApi(page, { initialApplications: [draft] });
      await mockAttachmentsApi(page);

      await page.goto('/application?id=draft-iban');
      await wizardStep1.expectLoaded();

      // Invalid IBAN blocks continuing.
      await wizardStep1.bankAccountInput.fill('FI0000000000000000');
      await wizardShell.clickSaveAndContinue();
      await expect(
        wizardStep1.mainLandmark.getByText(
          getEmployerFinnishText('application.form.errors.WrongIBANChecksum')
        )
      ).toBeVisible();

      // Foreign IBAN reveals notification and 5 required fields.
      await wizardStep1.bankAccountInput.fill(
        FOREIGN_IBAN_DATA.bank_account_number
      );
      await expect(wizardStep1.foreignIbanNotification).toBeVisible();
      await expect(wizardStep1.payeeNameInput).toBeVisible();
      await expect(wizardStep1.payeeAddressInput).toBeVisible();
      await expect(wizardStep1.bankSwiftBicInput).toBeVisible();
      await expect(wizardStep1.bankNameInput).toBeVisible();
      await expect(wizardStep1.bankAddressInput).toBeVisible();

      await wizardStep1.fillForeignIbanDetails({
        payee_name: FOREIGN_IBAN_DATA.payee_name,
        payee_address: FOREIGN_IBAN_DATA.payee_address,
        bank_swift_bic_code: FOREIGN_IBAN_DATA.bank_swift_bic_code,
        bank_name: FOREIGN_IBAN_DATA.bank_name,
        bank_address: FOREIGN_IBAN_DATA.bank_address,
      });

      // Switching back to Finnish IBAN hides and clears foreign fields.
      await wizardStep1.bankAccountInput.fill(
        FULL_WIZARD_FORM_DATA.bank_account_number
      );
      await expect(wizardStep1.foreignIbanNotification).toBeHidden();
      await expect(wizardStep1.payeeNameInput).toBeHidden();

      // Re-enter foreign IBAN, fill fields, and complete submission.
      await wizardStep1.bankAccountInput.fill(
        FOREIGN_IBAN_DATA.bank_account_number
      );
      await expect(wizardStep1.payeeNameInput).toHaveValue('');
      await wizardStep1.fillForeignIbanDetails({
        payee_name: FOREIGN_IBAN_DATA.payee_name,
        payee_address: FOREIGN_IBAN_DATA.payee_address,
        bank_swift_bic_code: FOREIGN_IBAN_DATA.bank_swift_bic_code,
        bank_name: FOREIGN_IBAN_DATA.bank_name,
        bank_address: FOREIGN_IBAN_DATA.bank_address,
      });

      await wizardShell.clickSaveAndContinue();
      await wizardStep2.expectLoaded();
      await wizardStep2.expectFieldText(
        'payee_name',
        FOREIGN_IBAN_DATA.payee_name
      );
      await wizardStep2.expectFieldText(
        'bank_swift_bic_code',
        FOREIGN_IBAN_DATA.bank_swift_bic_code
      );
      await wizardStep2.expectFieldText(
        'bank_name',
        FOREIGN_IBAN_DATA.bank_name
      );

      await wizardStep2.acceptTermsAndConditions();
      await wizardShell.clickSendApplication();
      await page.waitForURL(/\/thankyou\?id=draft-iban/);
      await thankYouPage.expectLoaded();
    }
  );

  employerTest(
    'supports selecting an office via the offices autocomplete search',
    async ({ page, wizardShell, wizardStep1, wizardStep2 }) => {
      const draft = createEmployerApplication({
        id: 'draft-office',
        status: EmployerApplicationStatus.DRAFT,
        office: '',
        summer_vouchers: [createSummerVoucher({ id: 'v-office' })],
      });

      await mockEmployerApplicationsApi(page, { initialApplications: [draft] });
      await mockOfficesResponse(page, [
        { name: 'Kalasataman toimisto' },
        { name: 'Pasilan yksikkö' },
      ]);

      await page.goto('/application?id=draft-office');
      await wizardStep1.expectLoaded();

      await wizardStep1.officeInput.fill('Pasila');
      const option = page.getByRole('option', { name: 'Pasilan yksikkö' });
      await expect(option).toBeVisible();
      await option.click();
      await expect(wizardStep1.officeInput).toHaveValue('Pasilan yksikkö');

      await wizardShell.clickSaveAndContinue();
      await wizardStep2.expectLoaded();
      await wizardStep2.expectFieldText('office', 'Pasilan yksikkö');
    }
  );
});
