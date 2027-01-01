import type Company from 'kesaseteli-shared/types/company';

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
