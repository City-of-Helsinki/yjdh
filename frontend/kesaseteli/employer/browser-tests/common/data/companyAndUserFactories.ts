import type Company from 'kesaseteli-shared/types/company';

export type MockOidcUserinfo = {
  id: string;
  name: string;
  email: string;
  given_name: string;
  family_name: string;
};

export const DEFAULT_EMPLOYER_USER: MockOidcUserinfo = {
  id: 'employer-user-1',
  name: 'Erja Esimies',
  email: 'erja.esimies@example.fi',
  given_name: 'Erja',
  family_name: 'Esimies',
};

export const DEFAULT_COMPANY: Company = {
  id: 'company-1',
  name: 'Helsingin Testiyritys Oy',
  business_id: '1234567-8',
  industry: 'Ohjelmistokehitys',
  company_form: 'OY',
  street_address: 'Esimerkkikatu 10',
  postcode: '00100',
  city: 'Helsinki',
};

export const DEFAULT_OFFICES: Array<{ name: string }> = [
  { name: 'Helsingin pääkonttori' },
  { name: 'Kampin toimipiste' },
  { name: 'Pasilan yksikkö' },
  { name: 'Kalasataman toimisto' },
];

export const createOidcUserinfo = (
  overrides: Partial<MockOidcUserinfo> = {}
): MockOidcUserinfo => ({
  ...DEFAULT_EMPLOYER_USER,
  ...overrides,
});

export const createCompany = (overrides: Partial<Company> = {}): Company => ({
  ...DEFAULT_COMPANY,
  ...overrides,
});

export const createEmptyCompany = (): Partial<Company> => ({
  id: '',
  name: '',
  business_id: '',
});
