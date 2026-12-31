import type { Page, Route } from '@playwright/test';
import { EmployerApplicationStatus } from 'kesaseteli-shared/constants/employer-application-status';
import type Employment from 'kesaseteli-shared/types/employment';

import {
  createEmployerApplication,
  createEmptySummerVoucher,
} from '../factories/employerApplication';
import type { MockEmployerApplicationRecord } from '../types/employerApplication';
import {
  buildBackendUrlPattern,
  escapeRegExp,
  fulfillCorsJsonResponse,
  fulfillCorsPreflight,
  MOCKED_BACKEND_ORIGIN,
  parseJsonRequestBody,
} from './corsRouteHelper';

export type EmployerApplicationStoreOptions = {
  initialApplications?: MockEmployerApplicationRecord[];
  onListRequest?: (params: URLSearchParams) => void;
  onCreateRequest?: (body: Record<string, unknown>) => void;
  onUpdateRequest?: (id: string, body: Record<string, unknown>) => void;
  onDeleteRequest?: (id: string) => void;
};

export type EmployerApplicationStore = {
  applications: MockEmployerApplicationRecord[];
  getById: (id: string) => MockEmployerApplicationRecord | undefined;
  upsert: (application: MockEmployerApplicationRecord) => void;
};

const mergeVouchers = (
  applicationId: string,
  existingVouchers: Employment[],
  incomingVouchers?: Employment[]
): Employment[] =>
  (incomingVouchers ?? existingVouchers).map((incomingVoucher, index) => {
    const previousVoucher = existingVouchers[index];
    const attachments =
      incomingVoucher.attachments ?? previousVoucher?.attachments ?? [];
    const employmentContract = incomingVoucher.employment_contract?.length
      ? incomingVoucher.employment_contract
      : attachments.filter((a) => a.attachment_type === 'employment_contract');
    const payslip = incomingVoucher.payslip?.length
      ? incomingVoucher.payslip
      : attachments.filter((a) => a.attachment_type === 'payslip');

    return {
      ...previousVoucher,
      ...incomingVoucher,
      id:
        incomingVoucher.id ??
        previousVoucher?.id ??
        `${applicationId}-voucher-${index + 1}`,
      attachments:
        attachments.length > 0
          ? attachments
          : [...employmentContract, ...payslip],
      employment_contract: employmentContract,
      payslip,
    };
  });

const applyApplicationUpdate = (
  existing: MockEmployerApplicationRecord,
  id: string,
  payload: Partial<MockEmployerApplicationRecord>
): MockEmployerApplicationRecord => {
  const isFirstSubmission =
    payload.status === EmployerApplicationStatus.SUBMITTED &&
    !existing.submitted_at;

  return {
    ...existing,
    ...payload,
    id,
    company: existing.company,
    summer_vouchers: mergeVouchers(
      id,
      existing.summer_vouchers,
      payload.summer_vouchers
    ),
    modified_at: new Date().toISOString(),
    submitted_at: isFirstSubmission
      ? new Date().toISOString()
      : payload.submitted_at ?? existing.submitted_at,
  };
};

const filterApplications = (
  applications: MockEmployerApplicationRecord[],
  params: URLSearchParams
): MockEmployerApplicationRecord[] => {
  let filtered = [...applications];
  if (params.get('only_mine') === 'true') {
    filtered = filtered.filter((app) => app.is_mine === true);
  }
  const yearParam = params.get('created_at__year');
  if (yearParam) {
    filtered = filtered.filter((app) =>
      (app.created_at || app.modified_at || '').startsWith(yearParam)
    );
  }
  return filtered;
};

const buildListResponseBody = (
  filtered: MockEmployerApplicationRecord[],
  params: URLSearchParams
): unknown => {
  const limitParam = params.get('limit');
  const offsetParam = params.get('offset');
  if (limitParam === null && offsetParam === null) {
    return filtered;
  }

  const limit = limitParam !== null ? Number(limitParam) : 15;
  const offset = offsetParam !== null ? Number(offsetParam) : 0;
  const results = filtered.slice(offset, offset + limit);

  return {
    count: filtered.length,
    next:
      offset + limit < filtered.length
        ? `${MOCKED_BACKEND_ORIGIN}/v1/employerapplications/?limit=${limit}&offset=${
            offset + limit
          }`
        : null,
    previous:
      offset > 0
        ? `${MOCKED_BACKEND_ORIGIN}/v1/employerapplications/?limit=${limit}&offset=${Math.max(
            0,
            offset - limit
          )}`
        : null,
    results,
  };
};

const handleDetailRequest = async (
  route: Route,
  detailPattern: RegExp,
  applications: MockEmployerApplicationRecord[],
  options: EmployerApplicationStoreOptions
): Promise<void> => {
  const request = route.request();
  const method = request.method();
  if (method === 'OPTIONS') {
    await fulfillCorsPreflight(route);
    return;
  }

  const id = request.url().match(detailPattern)?.[1] ?? '';
  const existingIndex = applications.findIndex((app) => app.id === id);

  if (method === 'GET') {
    await fulfillCorsJsonResponse(
      route,
      existingIndex === -1
        ? { status: 404, body: { detail: 'Not found.' } }
        : { status: 200, body: applications[existingIndex] }
    );
    return;
  }

  if (method === 'PUT') {
    const payload =
      parseJsonRequestBody<Partial<MockEmployerApplicationRecord>>(request);
    options.onUpdateRequest?.(id, payload as Record<string, unknown>);
    if (existingIndex === -1) {
      await fulfillCorsJsonResponse(route, {
        status: 404,
        body: { detail: 'Not found.' },
      });
      return;
    }
    const updated = applyApplicationUpdate(
      applications[existingIndex],
      id,
      payload
    );
    applications.splice(existingIndex, 1, updated);
    await fulfillCorsJsonResponse(route, { status: 200, body: updated });
    return;
  }

  if (method === 'DELETE') {
    options.onDeleteRequest?.(id);
    if (existingIndex === -1) {
      await fulfillCorsJsonResponse(route, {
        status: 404,
        body: { detail: 'Not found.' },
      });
      return;
    }
    applications.splice(existingIndex, 1);
    await fulfillCorsJsonResponse(route, { status: 204 });
    return;
  }

  await route.fallback();
};

/**
 * Installs stateful route mocks for `/v1/employerapplications/` endpoints.
 *
 * Mirrors the real backend's dual response shape:
 * - Unpaginated requests (no `limit`/`offset`, used by `index.tsx` & `thankyou.tsx`)
 *   receive a raw JSON array (`Application[]`).
 * - Paginated requests (`limit` or `offset` present, used by `ApplicationTable`)
 *   receive `{ count, next, previous, results }`.
 */
export const mockEmployerApplicationsApi = async (
  page: Page,
  options: EmployerApplicationStoreOptions = {}
): Promise<EmployerApplicationStore> => {
  const { initialApplications = [], onListRequest, onCreateRequest } = options;
  const applications: MockEmployerApplicationRecord[] = initialApplications.map(
    (application) => structuredClone(application)
  );
  let createdCounter = 1;

  const listPattern = buildBackendUrlPattern('/v1/employerapplications/');
  const detailPattern = new RegExp(
    `^${escapeRegExp(MOCKED_BACKEND_ORIGIN)}/v1/employerapplications/([^/]+)/$`
  );

  await page.route(detailPattern, async (route) => {
    await handleDetailRequest(route, detailPattern, applications, options);
  });

  await page.route(listPattern, async (route) => {
    const request = route.request();
    const method = request.method();
    if (method === 'OPTIONS') {
      await fulfillCorsPreflight(route);
      return;
    }

    if (method === 'GET') {
      const url = new URL(request.url());
      onListRequest?.(url.searchParams);
      const filtered = filterApplications(applications, url.searchParams);
      await fulfillCorsJsonResponse(route, {
        status: 200,
        body: buildListResponseBody(filtered, url.searchParams),
      });
      return;
    }

    if (method === 'POST') {
      const payload = parseJsonRequestBody<Record<string, unknown>>(request);
      onCreateRequest?.(payload);
      const newId = `draft-new-${createdCounter}`;
      createdCounter += 1;

      const created = createEmployerApplication({
        id: newId,
        status: EmployerApplicationStatus.DRAFT,
        language: (payload.language as 'fi' | 'sv' | 'en') ?? 'fi',
        contact_person_name: '',
        contact_person_email: '',
        contact_person_phone_number: '',
        street_address: '',
        bank_account_number: '',
        office: '',
        cost_center: '',
        summer_vouchers: [createEmptySummerVoucher(`${newId}-voucher-1`)],
      });
      applications.unshift(created);
      await fulfillCorsJsonResponse(route, { status: 201, body: created });
      return;
    }

    await route.fallback();
  });

  return {
    applications,
    getById: (id) => applications.find((app) => app.id === id),
    upsert: (application) => {
      const index = applications.findIndex((app) => app.id === application.id);
      if (index === -1) {
        applications.push(application);
      } else {
        applications[index] = application;
      }
    },
  };
};

export const mockEmployerApplicationsListFailure = async (
  page: Page,
  status = 500
): Promise<void> => {
  await page.route(
    buildBackendUrlPattern('/v1/employerapplications/'),
    async (route) => {
      const request = route.request();
      if (request.method() === 'OPTIONS') {
        await fulfillCorsPreflight(route);
        return;
      }
      if (request.method() === 'GET') {
        await fulfillCorsJsonResponse(route, {
          status,
          body: { detail: 'Internal server error' },
        });
        return;
      }
      await route.fallback();
    }
  );
};

export const mockEmployerApplicationUpdateFailure = async (
  page: Page,
  applicationId: string,
  status = 500
): Promise<void> => {
  await page.route(
    buildBackendUrlPattern(`/v1/employerapplications/${applicationId}/`),
    async (route) => {
      const request = route.request();
      if (request.method() === 'OPTIONS') {
        await fulfillCorsPreflight(route);
        return;
      }
      if (request.method() === 'PUT') {
        await fulfillCorsJsonResponse(route, {
          status,
          body: { detail: 'Internal server error' },
        });
        return;
      }
      await route.fallback();
    }
  );
};

export const mockEmployerExcelDownload = async (
  page: Page,
  onDownload?: (url: string) => void
): Promise<void> => {
  await page.route(
    buildBackendUrlPattern('/excel-download/employer-applications/'),
    async (route) => {
      onDownload?.(route.request().url());
      await route.fulfill({
        status: 200,
        headers: {
          'content-type':
            'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet',
          'content-disposition': 'attachment; filename="applications.xlsx"',
        },
        body: Buffer.from('mock-xlsx-content'),
      });
    }
  );
};
