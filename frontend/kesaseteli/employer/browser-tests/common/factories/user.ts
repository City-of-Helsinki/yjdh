import { DEFAULT_EMPLOYER_USER } from '../data/user';
import type { MockOidcUserinfo } from '../types/user';

export const createOidcUserinfo = (
  overrides: Partial<MockOidcUserinfo> = {}
): MockOidcUserinfo => ({
  ...DEFAULT_EMPLOYER_USER,
  ...overrides,
});
