import { EmployerApplicationStatus } from 'kesaseteli-shared/constants/employer-application-status';
import { convertToUIDateFormat } from 'shared/utils/date.utils';

import { expectNoWcagViolations } from '../common/accessibility/expectNoWcagViolations';
import {
  DEFAULT_EMPLOYEE_FETCH_DATA,
  FULL_WIZARD_FORM_DATA,
} from '../common/data/employerApplication';
import {
  createEmployerApplication,
  createEmptySummerVoucher,
} from '../common/factories/employerApplication';
import { employerTest, expect } from '../common/fixtures/employerTestFixtures';
import { mockEmployerApplicationsApi } from '../common/mocks/employerApplicationApiMocks';
import {
  mockAttachmentsApi,
  mockFetchEmployeeData,
} from '../common/mocks/wizardApiMocks';

employerTest.describe('Application wizard core flow', () => {
  employerTest(
    'creates, fills, uploads attachments, reviews summary, submits, and creates another with pre-filled employer data',
    async ({
      page,
      dashboardPage,
      wizardShell,
      wizardStep1,
      wizardStep2,
      thankYouPage,
    }) => {
      const store = await mockEmployerApplicationsApi(page, {
        initialApplications: [],
      });
      await mockFetchEmployeeData(page);
      await mockAttachmentsApi(page);

      await dashboardPage.goto();
      await dashboardPage.expectLoaded();
      await dashboardPage.createNewApplicationButton.click();

      await page.waitForURL(/\/application\?id=draft-new-1/);
      await wizardStep1.expectLoaded();

      await wizardStep1.fillEmployerDetails({
        contact_person_name: FULL_WIZARD_FORM_DATA.contact_person_name,
        contact_person_email: FULL_WIZARD_FORM_DATA.contact_person_email,
        contact_person_phone_number:
          FULL_WIZARD_FORM_DATA.contact_person_phone_number,
        street_address: FULL_WIZARD_FORM_DATA.street_address,
        bank_account_number: FULL_WIZARD_FORM_DATA.bank_account_number,
        office: FULL_WIZARD_FORM_DATA.office,
        cost_center: FULL_WIZARD_FORM_DATA.cost_center,
      });

      await wizardStep1.fetchEmployee(
        FULL_WIZARD_FORM_DATA.employee_name,
        FULL_WIZARD_FORM_DATA.summer_voucher_serial_number
      );
      await expect(wizardStep1.employeePhoneInput).toBeEnabled();
      await expect(wizardStep1.employeeBirthdateInput).toHaveValue(
        convertToUIDateFormat(DEFAULT_EMPLOYEE_FETCH_DATA.employee_birthdate)
      );

      await wizardStep1.uploadAttachment(
        'employment_contract',
        'tyosopimus.pdf'
      );
      await wizardStep1.uploadAttachment('payslip', 'palkkalaskelma.pdf');

      await wizardStep1.fillEmploymentDetails({
        employment_postcode: FULL_WIZARD_FORM_DATA.employment_postcode,
        employment_start_date: convertToUIDateFormat(
          FULL_WIZARD_FORM_DATA.employment_start_date
        ),
        employment_end_date: convertToUIDateFormat(
          FULL_WIZARD_FORM_DATA.employment_end_date
        ),
        employment_work_hours: FULL_WIZARD_FORM_DATA.employment_work_hours,
        employment_description: FULL_WIZARD_FORM_DATA.employment_description,
        employment_salary_paid: FULL_WIZARD_FORM_DATA.employment_salary_paid,
        job_type_label: 'Toimisto- ja mediatyö',
        hired_without_voucher_assessment:
          FULL_WIZARD_FORM_DATA.hired_without_voucher_assessment,
      });

      await expectNoWcagViolations(page, 'Application wizard step 1');

      await wizardShell.clickSaveAndContinue();
      await wizardStep2.expectLoaded();

      await wizardStep2.expectFieldText(
        'contact_person_name',
        FULL_WIZARD_FORM_DATA.contact_person_name
      );
      await wizardStep2.expectFieldText(
        'contact_person_email',
        FULL_WIZARD_FORM_DATA.contact_person_email
      );
      await wizardStep2.expectFieldText('office', FULL_WIZARD_FORM_DATA.office);
      await wizardStep2.expectFieldText(
        'cost_center',
        FULL_WIZARD_FORM_DATA.cost_center
      );
      await expect(wizardStep2.summaryContainer).toContainText(
        FULL_WIZARD_FORM_DATA.employee_name
      );
      await expect(wizardStep2.summaryContainer).toContainText(
        'tyosopimus.pdf'
      );
      await expect(wizardStep2.summaryContainer).toContainText(
        'palkkalaskelma.pdf'
      );

      await expectNoWcagViolations(page, 'Application wizard step 2 (summary)');

      await wizardStep2.acceptTermsAndConditions();
      await wizardShell.clickSendApplication();

      await page.waitForURL(/\/thankyou\?id=draft-new-1/);
      await thankYouPage.expectLoaded(FULL_WIZARD_FORM_DATA.employee_name);
      expect(store.getById('draft-new-1')?.status).toBe(
        EmployerApplicationStatus.SUBMITTED
      );

      await expectNoWcagViolations(page, 'Thank you page');

      // Create another application from Thank You page and verify employer prefill without employee leakage.
      await thankYouPage.addAnotherButton.click();
      await page.waitForURL(/\/application\?id=draft-new-2/);
      await wizardStep1.expectLoaded();

      await expect(wizardStep1.contactPersonNameInput).toHaveValue(
        FULL_WIZARD_FORM_DATA.contact_person_name
      );
      await expect(wizardStep1.contactPersonEmailInput).toHaveValue(
        FULL_WIZARD_FORM_DATA.contact_person_email
      );
      await expect(wizardStep1.employeeNameInput).toHaveValue('');
      await expect(wizardStep1.serialNumberInput).toHaveValue('');
      await expect(wizardStep1.employeePhoneInput).toHaveValue('');
      await expect(wizardStep1.employmentPostcodeInput).toHaveValue('');
      await expect(wizardStep1.startDateInput).toHaveValue('');
      await expect(wizardStep1.endDateInput).toHaveValue('');
    }
  );

  employerTest(
    'resumes existing draft from Thank You page without creating a second draft',
    async ({ page, thankYouPage, wizardStep1 }) => {
      let createCalls = 0;
      const submittedApp = createEmployerApplication({
        id: 'app-submitted-1',
        status: EmployerApplicationStatus.SUBMITTED,
      });
      const existingDraft = createEmployerApplication({
        id: 'app-existing-draft',
        status: EmployerApplicationStatus.DRAFT,
        summer_vouchers: [createEmptySummerVoucher('v-existing-draft')],
      });

      await mockEmployerApplicationsApi(page, {
        initialApplications: [submittedApp, existingDraft],
        onCreateRequest: () => {
          createCalls += 1;
        },
      });

      await page.goto('/thankyou?id=app-submitted-1');
      await thankYouPage.expectLoaded();

      await thankYouPage.addAnotherButton.click();
      await page.waitForURL(/\/application\?id=app-existing-draft/);
      await wizardStep1.expectLoaded();
      expect(createCalls).toBe(0);
    }
  );

  employerTest(
    'preserves saved data across reload and does not overwrite dirty edits when moving between steps',
    async ({ page, wizardShell, wizardStep1, wizardStep2 }) => {
      const draft = createEmployerApplication({
        id: 'draft-reload',
        status: EmployerApplicationStatus.DRAFT,
        summer_vouchers: [
          {
            ...createEmployerApplication().summer_vouchers[0],
            id: 'v-reload',
          },
        ],
      });

      await mockEmployerApplicationsApi(page, {
        initialApplications: [draft],
      });
      await mockFetchEmployeeData(page);
      await mockAttachmentsApi(page);

      await page.goto('/application?id=draft-reload');
      await wizardStep1.expectLoaded();

      await page.reload();
      await wizardStep1.expectLoaded();
      await expect(wizardStep1.contactPersonNameInput).toHaveValue(
        FULL_WIZARD_FORM_DATA.contact_person_name
      );
      await expect(wizardStep1.employeeNameInput).toHaveValue(
        FULL_WIZARD_FORM_DATA.employee_name
      );

      // Modify phone number and verify it survives Step 1 -> Step 2 -> Step 1.
      const updatedPhone = '0509998877';
      await wizardStep1.employeePhoneInput.fill(updatedPhone);
      await wizardShell.clickSaveAndContinue();
      await wizardStep2.expectLoaded();
      await expect(wizardStep2.summaryContainer).toContainText(updatedPhone);

      await wizardShell.clickPrevious();
      await wizardStep1.expectLoaded();
      await expect(wizardStep1.employeePhoneInput).toHaveValue(updatedPhone);
    }
  );

  employerTest(
    'redirects submitted application URL to thankyou page and 404 application URL to /404',
    async ({ page, thankYouPage }) => {
      const submitted = createEmployerApplication({
        id: 'app-already-sent',
        status: EmployerApplicationStatus.SUBMITTED,
      });

      await mockEmployerApplicationsApi(page, {
        initialApplications: [submitted],
      });

      await page.goto('/application?id=app-already-sent');
      await page.waitForURL(/\/thankyou\?id=app-already-sent/);
      await thankYouPage.expectLoaded();

      await page.goto('/application?id=does-not-exist');
      await page.waitForURL(/\/404/);
    }
  );
});
