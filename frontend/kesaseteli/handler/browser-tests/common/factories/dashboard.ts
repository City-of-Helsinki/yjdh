import type { DashboardStatsResponse } from '../../../src/hooks/backend/useDashboardStatsQuery';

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
