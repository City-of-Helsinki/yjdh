import { EmployerApplicationStatus } from 'kesaseteli-shared/constants/employer-application-status';
import type Employment from 'kesaseteli-shared/types/employment';
import type { KesaseteliAttachment } from 'shared/types/attachment';

import type HandlerEmployerApplication from '../../../src/types/HandlerEmployerApplication';
import { DEFAULT_COMPANY } from '../data/company';
import { FULL_WIZARD_FORM_DATA } from '../data/employerApplication';
import type { MockEmployerApplicationRecord } from '../types/employerApplication';

export const getCurrentYear = (): string => String(new Date().getFullYear());

export const createMockAttachment = (
  overrides: Partial<KesaseteliAttachment> = {}
): KesaseteliAttachment => {
  const id = overrides.id ?? `att-${Math.random().toString(36).slice(2, 10)}`;
  const attachmentType = overrides.attachment_type ?? 'employment_contract';
  const fileName =
    overrides.attachment_file_name ??
    (attachmentType === 'payslip' ? 'palkkalaskelma.pdf' : 'tyosopimus.pdf');

  return {
    id,
    application: overrides.application ?? 'app-1',
    summer_voucher: overrides.summer_voucher ?? 'voucher-1',
    attachment_type: attachmentType,
    attachment_file_name: fileName,
    content_type: overrides.content_type ?? 'application/pdf',
    created_at: overrides.created_at ?? `${getCurrentYear()}-06-15T10:00:00Z`,
  };
};

export const createEmptySummerVoucher = (
  id = 'voucher-empty-1'
): Employment => ({
  id,
  summer_voucher_serial_number: '',
  employee_name: '',
  employee_birthdate: '',
  employee_phone_number: '',
  employee_home_city: '',
  employee_postcode: '',
  employee_school: '',
  employment_postcode: '',
  employment_start_date: '',
  employment_end_date: '',
  employment_description: '',
  attachments: [],
  employment_contract: [],
  payslip: [],
});

export const createSummerVoucher = (
  overrides: Partial<Employment> = {}
): Employment => {
  const id = overrides.id ?? 'voucher-1';
  const year = getCurrentYear();
  const contract = createMockAttachment({
    id: `${id}-contract`,
    summer_voucher: id,
    attachment_type: 'employment_contract',
    attachment_file_name: 'tyosopimus.pdf',
  });
  const payslip = createMockAttachment({
    id: `${id}-payslip`,
    summer_voucher: id,
    attachment_type: 'payslip',
    attachment_file_name: 'palkkalaskelma.pdf',
  });
  const employmentContract = overrides.employment_contract ?? [contract];
  const payslipList = overrides.payslip ?? [payslip];

  return {
    id,
    summer_voucher_serial_number: 'KS-123456',
    employee_name: 'Iines Insinööri',
    employee_birthdate: '2009-04-12',
    employee_phone_number: '040 1234567',
    employee_home_city: 'Helsinki',
    employee_postcode: '00100',
    employee_school: 'Helsingin lukio',
    employment_postcode: '00100',
    employment_start_date: `${year}-06-01`,
    employment_end_date: `${year}-07-15`,
    employment_work_hours: 60,
    employment_salary_paid: 1250,
    employment_description: 'Kesätyötehtävät',
    job_type: 'office_and_media',
    hired_without_voucher_assessment: 'yes',
    attachments: overrides.attachments ?? [
      ...employmentContract,
      ...payslipList,
    ],
    employment_contract: employmentContract,
    payslip: payslipList,
    ...overrides,
  };
};

export const createEmployerApplication = (
  overrides: Partial<MockEmployerApplicationRecord> = {}
): MockEmployerApplicationRecord => {
  const year = getCurrentYear();
  const id = overrides.id ?? 'app-1';
  const status = overrides.status ?? EmployerApplicationStatus.SUBMITTED;
  const isDraft = status === EmployerApplicationStatus.DRAFT;

  return {
    id,
    company: DEFAULT_COMPANY,
    status,
    submitted_at: isDraft ? '' : `${year}-06-20T09:30:00Z`,
    created_at: `${year}-06-15T08:00:00Z`,
    modified_at: `${year}-06-20T09:30:00Z`,
    language: 'fi',
    is_mine: true,
    contact_person_name: FULL_WIZARD_FORM_DATA.contact_person_name,
    contact_person_email: FULL_WIZARD_FORM_DATA.contact_person_email,
    contact_person_phone_number:
      FULL_WIZARD_FORM_DATA.contact_person_phone_number,
    street_address: FULL_WIZARD_FORM_DATA.street_address,
    bank_account_number: FULL_WIZARD_FORM_DATA.bank_account_number,
    office: FULL_WIZARD_FORM_DATA.office,
    cost_center: FULL_WIZARD_FORM_DATA.cost_center,
    is_separate_invoicer: false,
    invoicer_name: '',
    invoicer_email: '',
    invoicer_phone_number: '',
    summer_vouchers: [
      isDraft
        ? createEmptySummerVoucher(`${id}-voucher-1`)
        : createSummerVoucher({ id: `${id}-voucher-1` }),
    ],
    ...overrides,
  };
};

export const createHandlerEmployerApplication = (
  overrides: Partial<HandlerEmployerApplication> = {}
): HandlerEmployerApplication => {
  const year = getCurrentYear();
  const base = createEmployerApplication(
    overrides as Partial<MockEmployerApplicationRecord>
  );

  return {
    ...base,
    is_separate_invoicer: overrides.is_separate_invoicer ?? false,
    invoicer_name: overrides.invoicer_name ?? '',
    invoicer_email: overrides.invoicer_email ?? '',
    invoicer_phone_number: overrides.invoicer_phone_number ?? '',
    created_at: overrides.created_at ?? `${year}-06-15T08:00:00Z`,
    summer_vouchers:
      overrides.summer_vouchers ??
      base.summer_vouchers.map((voucher) => ({
        ...voucher,
        youth_application_id: 'youth-app-1',
        attachments: [...voucher.employment_contract, ...voucher.payslip].map(
          (attachment) => ({
            ...attachment,
            author_name: 'Erja Esimies',
          })
        ),
      })),
  };
};
