import type { Page } from '@playwright/test';
import type Employment from 'kesaseteli-shared/types/employment';
import type JobType from 'kesaseteli-shared/types/job-type';
import type { KesaseteliAttachment } from 'shared/types/attachment';

import { DEFAULT_EMPLOYEE_FETCH_DATA } from '../data/employerApplication';
import { createMockAttachment } from '../factories/employerApplication';
import { createJobTypes } from '../factories/jobTypes';
import {
  buildBackendUrlPattern,
  escapeRegExp,
  fulfillCorsBinaryResponse,
  fulfillCorsJsonResponse,
  fulfillCorsPreflight,
  MOCKED_BACKEND_ORIGIN,
  parseJsonRequestBody,
  registerBackendJsonRoute,
} from './corsRouteHelper';

export const mockJobTypes = async (
  page: Page,
  jobTypes: JobType[] = createJobTypes()
): Promise<void> => {
  await registerBackendJsonRoute(page, {
    pathPattern: buildBackendUrlPattern('/v1/job_types/'),
    method: 'GET',
    body: jobTypes,
  });
};

export const mockFetchEmployeeData = async (
  page: Page,
  {
    employeeData = DEFAULT_EMPLOYEE_FETCH_DATA,
    status = 200,
    errorBody,
    onRequest,
  }: {
    employeeData?: Partial<Employment>;
    status?: number;
    errorBody?: Record<string, unknown>;
    onRequest?: (body: Record<string, unknown>) => void;
  } = {}
): Promise<void> => {
  await page.route(
    buildBackendUrlPattern('/v1/youthapplications/fetch_employee_data/'),
    async (route) => {
      const request = route.request();
      if (request.method() === 'OPTIONS') {
        await fulfillCorsPreflight(route);
        return;
      }

      const body = parseJsonRequestBody<{
        employer_summer_voucher_id?: string;
        employee_name?: string;
        summer_voucher_serial_number?: string;
      }>(request);
      onRequest?.(body as Record<string, unknown>);

      if (status >= 400) {
        await fulfillCorsJsonResponse(route, {
          status,
          body: errorBody ?? { detail: 'Failed to fetch employee data' },
        });
        return;
      }

      await fulfillCorsJsonResponse(route, {
        status,
        body: {
          ...DEFAULT_EMPLOYEE_FETCH_DATA,
          ...employeeData,
          employer_summer_voucher_id: body.employer_summer_voucher_id,
          employee_name: body.employee_name,
        },
      });
    }
  );
};

export const mockAttachmentsApi = async (
  page: Page,
  {
    uploadStatus = 201,
    deleteStatus = 204,
    onUpload,
    onDelete,
  }: {
    uploadStatus?: number;
    deleteStatus?: number;
    onUpload?: (voucherId: string, attachmentType: string) => void;
    onDelete?: (voucherId: string, attachmentId: string) => void;
  } = {}
): Promise<void> => {
  const uploadPattern = new RegExp(
    `^${escapeRegExp(
      MOCKED_BACKEND_ORIGIN
    )}/v1/employersummervouchers/([^/]+)/attachments/$`
  );
  const itemPattern = new RegExp(
    `^${escapeRegExp(
      MOCKED_BACKEND_ORIGIN
    )}/v1/employersummervouchers/([^/]+)/attachments/([^/]+)/?$`
  );

  let attachmentCounter = 1;

  await page.route(uploadPattern, async (route) => {
    const request = route.request();
    if (request.method() === 'OPTIONS') {
      await fulfillCorsPreflight(route);
      return;
    }
    if (request.method() !== 'POST') {
      await route.fallback();
      return;
    }

    const match = request.url().match(uploadPattern);
    const voucherId = match?.[1] ?? 'voucher-1';
    const rawBody = request.postData() ?? '';
    const attachmentType = rawBody.includes('payslip')
      ? 'payslip'
      : 'employment_contract';
    const fileNameMatch = rawBody.match(/filename="([^"]+)"/);
    const fileName =
      fileNameMatch?.[1] ??
      (attachmentType === 'payslip' ? 'palkkalaskelma.pdf' : 'tyosopimus.pdf');

    onUpload?.(voucherId, attachmentType);

    if (uploadStatus >= 400) {
      await fulfillCorsJsonResponse(route, {
        status: uploadStatus,
        body: { detail: 'Upload failed' },
      });
      return;
    }

    const id = `mock-att-${attachmentCounter}`;
    attachmentCounter += 1;
    const attachment: KesaseteliAttachment = createMockAttachment({
      id,
      summer_voucher: voucherId,
      attachment_type: attachmentType,
      attachment_file_name: fileName,
    });

    await fulfillCorsJsonResponse(route, {
      status: uploadStatus,
      body: attachment,
    });
  });

  await page.route(itemPattern, async (route) => {
    const request = route.request();
    if (request.method() === 'OPTIONS') {
      await fulfillCorsPreflight(route);
      return;
    }

    const match = request.url().match(itemPattern);
    const voucherId = match?.[1] ?? 'voucher-1';
    const attachmentId = match?.[2] ?? '';

    if (request.method() === 'DELETE') {
      onDelete?.(voucherId, attachmentId);
      if (deleteStatus >= 400) {
        await fulfillCorsJsonResponse(route, {
          status: deleteStatus,
          body: { detail: 'Delete failed' },
        });
        return;
      }
      await fulfillCorsJsonResponse(route, { status: deleteStatus });
      return;
    }

    if (request.method() === 'GET') {
      await fulfillCorsBinaryResponse(route, {
        body: Buffer.from('%PDF-1.4 mock attachment'),
        contentType: 'application/pdf',
      });
      return;
    }

    await route.fallback();
  });
};
