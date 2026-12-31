import { type Locator, expect } from '@playwright/test';

import { getEmployerFinnishText } from '../translations/employerFinnishText';
import { BasePageModel } from './BasePageModel';

export class WizardStep1PageModel extends BasePageModel {
  get heading(): Locator {
    return this.mainLandmark.getByRole('heading', {
      name: getEmployerFinnishText('application.step1.header'),
    });
  }

  get contactPersonNameInput(): Locator {
    return this.mainLandmark.getByLabel('Yhteyshenkilön nimi');
  }

  get contactPersonEmailInput(): Locator {
    return this.mainLandmark.getByLabel('Yhteyshenkilön sähköposti');
  }

  get contactPersonPhoneInput(): Locator {
    return this.mainLandmark.getByLabel('Yhteyshenkilön puhelinnumero');
  }

  get streetAddressInput(): Locator {
    return this.mainLandmark.getByLabel('Yrityksen osoite');
  }

  get bankAccountInput(): Locator {
    return this.mainLandmark.getByLabel('Tilinumero');
  }

  get officeInput(): Locator {
    return this.mainLandmark.getByRole('combobox', {
      name: 'Toimipiste',
    });
  }

  get costCenterInput(): Locator {
    return this.mainLandmark.getByLabel('Kustannuspaikka');
  }

  get foreignIbanNotification(): Locator {
    return this.mainLandmark.getByTestId('foreign-iban-notification');
  }

  get payeeNameInput(): Locator {
    return this.mainLandmark.getByLabel('Maksunsaajan nimi');
  }

  get payeeAddressInput(): Locator {
    return this.mainLandmark.getByLabel('Maksunsaajan osoite');
  }

  get bankSwiftBicInput(): Locator {
    return this.mainLandmark.getByLabel('Pankin SWIFT / BIC koodi');
  }

  get bankNameInput(): Locator {
    return this.mainLandmark.getByLabel('Pankin nimi');
  }

  get bankAddressInput(): Locator {
    return this.mainLandmark.getByLabel('Pankin käyntiosoite');
  }

  get employeeNameInput(): Locator {
    return this.mainLandmark.getByLabel('Työntekijän nimi');
  }

  get serialNumberInput(): Locator {
    return this.mainLandmark.getByLabel('Kesäsetelin sarjanumero');
  }

  get fetchEmployeeButton(): Locator {
    return this.mainLandmark.getByRole('button', {
      name: getEmployerFinnishText(
        'application.step1.employment_section.fetch_employment'
      ),
    });
  }

  get employeeBirthdateInput(): Locator {
    return this.mainLandmark.getByLabel('Syntymäaika');
  }

  get employeePhoneInput(): Locator {
    return this.mainLandmark.getByLabel(/^puhelinnumero(?:\s*\*|$)/i);
  }

  get employmentPostcodeInput(): Locator {
    return this.mainLandmark.getByLabel('Työn suorituspaikan postinumero');
  }

  get startDateInput(): Locator {
    return this.mainLandmark.getByLabel('Työsuhteen alkamispäivä');
  }

  get endDateInput(): Locator {
    return this.mainLandmark.getByLabel('Työsuhteen päättymispäivä');
  }

  get workHoursInput(): Locator {
    return this.mainLandmark.getByLabel('Tehdyt työtunnit');
  }

  get descriptionInput(): Locator {
    return this.mainLandmark.getByLabel('Kuvaus työtehtävistä');
  }

  get salaryPaidInput(): Locator {
    return this.mainLandmark.getByLabel('Maksettu palkka (€)');
  }

  get jobTypeSelectButton(): Locator {
    return this.mainLandmark.getByRole('combobox', {
      name: /^työtehtävien pääluokka/i,
    });
  }

  get errorSummary(): Locator {
    return this.mainLandmark.getByText(
      getEmployerFinnishText('application.form.notification.title')
    );
  }

  getAttachmentFileInput(
    attachmentType: 'employment_contract' | 'payslip'
  ): Locator {
    return this.mainLandmark.locator(
      `input[type="file"][name="summer_vouchers.0.${attachmentType}"], [data-testid="${attachmentType}"] input[type="file"]`
    );
  }

  async expectLoaded(): Promise<void> {
    await this.waitForMainVisible();
    await expect(this.heading).toBeVisible();
    await expect(this.contactPersonNameInput).toBeVisible();
  }

  async fillEmployerDetails(data: {
    contact_person_name: string;
    contact_person_email: string;
    contact_person_phone_number: string;
    street_address: string;
    bank_account_number: string;
    office?: string;
    cost_center?: string;
  }): Promise<void> {
    await this.contactPersonNameInput.fill(data.contact_person_name);
    await this.contactPersonEmailInput.fill(data.contact_person_email);
    await this.contactPersonPhoneInput.fill(data.contact_person_phone_number);
    await this.streetAddressInput.fill(data.street_address);
    await this.bankAccountInput.fill(data.bank_account_number);
    if (data.office) {
      await this.officeInput.fill(data.office);
    }
    if (data.cost_center) {
      await this.costCenterInput.fill(data.cost_center);
    }
  }

  async fillForeignIbanDetails(data: {
    payee_name: string;
    payee_address: string;
    bank_swift_bic_code: string;
    bank_name: string;
    bank_address: string;
  }): Promise<void> {
    await this.payeeNameInput.fill(data.payee_name);
    await this.payeeAddressInput.fill(data.payee_address);
    await this.bankSwiftBicInput.fill(data.bank_swift_bic_code);
    await this.bankNameInput.fill(data.bank_name);
    await this.bankAddressInput.fill(data.bank_address);
  }

  async fetchEmployee(
    employeeName: string,
    serialNumber: string
  ): Promise<void> {
    await this.employeeNameInput.fill(employeeName);
    await this.serialNumberInput.fill(serialNumber);
    await expect(this.fetchEmployeeButton).toBeEnabled();
    await this.fetchEmployeeButton.click();
  }

  async uploadAttachment(
    attachmentType: 'employment_contract' | 'payslip',
    fileName: string
  ): Promise<void> {
    const fileInput = this.mainLandmark.locator(
      `[id="summer_vouchers.0.${attachmentType}"] input[type="file"], input[type="file"]`
    );
    const index = attachmentType === 'employment_contract' ? 0 : 1;
    const directInput = this.getAttachmentFileInput(attachmentType);
    const targetInput = (await directInput.count())
      ? directInput.first()
      : fileInput.nth(index);

    await targetInput.setInputFiles({
      name: fileName,
      mimeType: 'application/pdf',
      buffer: Buffer.from(`%PDF-1.4 mock ${fileName}`),
    });
    await expect(this.mainLandmark.getByText(fileName)).toBeVisible();
  }

  async fillEmploymentDetails(data: {
    employment_postcode: string;
    employment_start_date: string;
    employment_end_date: string;
    employment_work_hours: string;
    employment_description: string;
    employment_salary_paid: string;
    job_type_label: string;
    hired_without_voucher_assessment: 'yes' | 'no' | 'maybe';
  }): Promise<void> {
    await this.employmentPostcodeInput.fill(data.employment_postcode);
    await this.startDateInput.fill(data.employment_start_date);
    await this.endDateInput.fill(data.employment_end_date);
    await this.workHoursInput.fill(data.employment_work_hours);
    await this.descriptionInput.fill(data.employment_description);
    await this.salaryPaidInput.fill(data.employment_salary_paid);

    await this.jobTypeSelectButton.click();
    await this.page
      .getByRole('option', { name: data.job_type_label, exact: true })
      .click();
    await this.page.keyboard.press('Escape');
    await expect(this.page.getByRole('listbox')).toBeHidden();

    const radioLabel = getEmployerFinnishText(
      `application.form.selectionGroups.hired_without_voucher_assessment.${data.hired_without_voucher_assessment}`
    );
    await this.mainLandmark.getByText(radioLabel, { exact: true }).click();
  }
}
