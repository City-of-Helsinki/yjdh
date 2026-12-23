import type { DashboardStatsResponse } from '../../../src/hooks/backend/useDashboardStatsQuery';
import type {
  Assignee,
  PaginatedResponse,
} from '../../../src/types/application';

export type MockOidcUserinfo = {
  id: string;
  name: string;
  given_name: string;
  family_name: string;
  email: string;
  is_staff: boolean;
};

export type MockCurrentUserProfile = {
  id: string;
  username: string;
  name: string;
  email: string;
  is_staff: boolean;
  is_approver: boolean;
};

export const DEFAULT_HANDLER_USER: MockOidcUserinfo = {
  id: 'handler-user-1',
  name: 'Käsittelijä Käyttäjä',
  given_name: 'Käsittelijä',
  family_name: 'Käyttäjä',
  email: 'kasittelija@example.hel.fi',
  is_staff: true,
};

export const DEFAULT_APPROVER_USER: MockOidcUserinfo = {
  id: 'approver-user-1',
  name: 'Hyväksyjä Käyttäjä',
  given_name: 'Hyväksyjä',
  family_name: 'Käyttäjä',
  email: 'hyvaksyja@example.hel.fi',
  is_staff: true,
};

export const OTHER_HANDLER_USER: MockOidcUserinfo = {
  id: 'handler-user-2',
  name: 'Toinen Käsittelijä',
  given_name: 'Toinen',
  family_name: 'Käsittelijä',
  email: 'toinen.kasittelija@example.hel.fi',
  is_staff: true,
};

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

export const createDashboardStatsResponse = (
  overrides: Partial<DashboardStatsResponse> = {}
): DashboardStatsResponse => ({
  youth_applications: {
    pending: 4,
    processed: 9,
    raw_counts: {},
    ...overrides.youth_applications,
  },
  employer_applications: {
    pending: 3,
    processed: 7,
    raw_counts: {},
    ...overrides.employer_applications,
  },
});

export const createPaginatedListResponse = <TItem>(
  results: TItem[],
  overrides: Partial<PaginatedResponse<TItem>> = {}
): PaginatedResponse<TItem> => ({
  count: results.length,
  next: null,
  previous: null,
  results,
  ...overrides,
});
