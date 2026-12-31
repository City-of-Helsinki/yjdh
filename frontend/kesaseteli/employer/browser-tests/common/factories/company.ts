import type Company from 'kesaseteli-shared/types/company';

import { DEFAULT_COMPANY } from '../data/company';

export const createCompany = (overrides: Partial<Company> = {}): Company => ({
  ...DEFAULT_COMPANY,
  ...overrides,
});

export const createEmptyCompany = (): Partial<Company> => ({
  id: '',
  name: '',
  business_id: '',
});
