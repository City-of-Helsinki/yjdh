import type Company from '@frontend/kesaseteli-shared/src/types/company';

import type { EmployerApplication } from '../../../src/types/application';
import type HandlerEmployerApplication from '../../../src/types/HandlerEmployerApplication';
import type { HandlerSummerVoucher } from '../../../src/types/HandlerEmployerApplication';

const CURRENT_YEAR = new Date().getFullYear();

export const createEmployerCompany = (
  overrides: Partial<Company> = {}
): Company => ({
  id: 'company-1',
  name: 'Testiyritys Oy',
  business_id: '1234567-8',
  industry: 'Ohjelmistokehitys',
  street_address: 'Aleksanterinkatu 1',
  postcode: '00100',
  city: 'Helsinki',
  company_form: 'oy',
  ...overrides,
});

export const createEmployerSummerVoucher = (
  overrides: Partial<HandlerSummerVoucher> = {}
): HandlerSummerVoucher => ({
  id: 'voucher-1',
  summer_voucher_serial_number: 'KS-2026-0001',
  employee_name: 'Nuori Työntekijä',
  employee_birthdate: `${CURRENT_YEAR - 16}-01-01`,
  employee_school: 'Helsingin lukio',
  employee_phone_number: '0401234567',
  employee_home_city: 'Helsinki',
  employee_postcode: '00100',
  employment_postcode: '00100',
  employment_start_date: `${CURRENT_YEAR}-06-01`,
  employment_end_date: `${CURRENT_YEAR}-06-30`,
  employment_work_hours: 60,
  employment_salary_paid: 1200,
  employment_description: 'Asiakaspalvelutehtävät',
  hired_without_voucher_assessment: 'yes',
  attachments: [],
  employment_contract: [],
  payslip: [],
  ...overrides,
});

export const createEmployerApplicationListItem = (
  overrides: Partial<EmployerApplication> = {}
): EmployerApplication => ({
  id: 'employer-app-1',
  status: 'submitted' as EmployerApplication['status'],
  created_at: `${CURRENT_YEAR}-06-10T09:00:00Z`,
  submitted_at: `${CURRENT_YEAR}-06-10T10:00:00Z`,
  modified_at: `${CURRENT_YEAR}-06-10T10:00:00Z`,
  assignee: null,
  company: {
    name: 'Testiyritys Oy',
    business_id: '1234567-8',
  },
  summer_vouchers: [
    {
      id: 'voucher-1',
      employee_name: 'Nuori Työntekijä',
      summer_voucher_serial_number: 'KS-2026-0001',
    },
  ],
  ...overrides,
});

export const createEmployerApplication = (
  overrides: Partial<HandlerEmployerApplication> = {}
): HandlerEmployerApplication => ({
  id: 'employer-app-1',
  status: 'application_handling' as HandlerEmployerApplication['status'],
  company: createEmployerCompany(),
  contact_person_name: 'Yhteyshenkilö Testaaja',
  contact_person_email: 'yhteyshenkilo@testiyritys.example.fi',
  contact_person_phone_number: '0407654321',
  street_address: 'Aleksanterinkatu 1',
  bank_account_number: 'FI2112345600000785',
  is_separate_invoicer: false,
  invoicer_name: '',
  invoicer_email: '',
  invoicer_phone_number: '',
  language: 'fi',
  created_at: `${CURRENT_YEAR}-06-10T09:00:00Z`,
  submitted_at: `${CURRENT_YEAR}-06-10T10:00:00Z`,
  modified_at: `${CURRENT_YEAR}-06-10T10:00:00Z`,
  assignee: null,
  summer_vouchers: [createEmployerSummerVoucher()],
  ...overrides,
});
