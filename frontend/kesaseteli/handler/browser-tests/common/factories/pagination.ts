import type { PaginatedResponse } from '../../../src/types/application';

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
