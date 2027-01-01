import type { Assignee } from '../../../src/types/application';
import { DEFAULT_HANDLER_USER } from '../data/users';
import type { MockCurrentUserProfile, MockOidcUserinfo } from '../types/user';

export const createOidcUserinfo = (
  overrides: Partial<MockOidcUserinfo> = {}
): MockOidcUserinfo => ({
  ...DEFAULT_HANDLER_USER,
  ...overrides,
});

export const createCurrentUserProfile = (
  overrides: Partial<MockCurrentUserProfile> = {}
): MockCurrentUserProfile => ({
  id: DEFAULT_HANDLER_USER.id,
  username: DEFAULT_HANDLER_USER.id,
  name: DEFAULT_HANDLER_USER.name,
  email: DEFAULT_HANDLER_USER.email,
  is_staff: true,
  is_approver: false,
  ...overrides,
});

export const createAssigneeUser = (
  overrides: Partial<Assignee> = {}
): Assignee => ({
  id: DEFAULT_HANDLER_USER.id,
  name: DEFAULT_HANDLER_USER.name,
  ...overrides,
});
