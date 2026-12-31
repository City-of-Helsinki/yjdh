const CURRENT_YEAR = String(new Date().getFullYear());

export const DEFAULT_EMPLOYEE_FETCH_DATA = {
  employee_phone_number: '040 1234567',
  employee_home_city: 'Helsinki',
  employee_postcode: '00100',
  employee_school: 'Testikoulu',
  employee_birthdate: '2009-04-12',
};

export const FULL_WIZARD_FORM_DATA = {
  contact_person_name: 'Erja Esimies',
  contact_person_email: 'erja.esimies@example.fi',
  contact_person_phone_number: '040 7654321',
  street_address: 'Esimerkkikatu 10, 00100 Helsinki',
  bank_account_number: 'FI2112345600000785',
  office: 'Kampin toimipiste',
  cost_center: 'KP-100',
  employee_name: 'Iines Insinööri',
  summer_voucher_serial_number: 'KS-123456',
  employment_postcode: '00100',
  employment_start_date: `${CURRENT_YEAR}-06-01`,
  employment_end_date: `${CURRENT_YEAR}-07-15`,
  employment_work_hours: '60',
  employment_description: 'Monipuoliset kesätyötehtävät toimistolla.',
  employment_salary_paid: '1250',
  job_type: 'office_and_media',
  hired_without_voucher_assessment: 'yes' as const,
};

export const FOREIGN_IBAN_DATA = {
  bank_account_number: 'DE89370400440532013000',
  payee_name: 'Foreign Payee Ltd',
  payee_address: 'Beispielstrasse 1, 10115 Berlin',
  bank_swift_bic_code: 'COBADEFFXXX',
  bank_name: 'Commerzbank AG',
  bank_address: 'Kaiserplatz 1, 60311 Frankfurt',
};
