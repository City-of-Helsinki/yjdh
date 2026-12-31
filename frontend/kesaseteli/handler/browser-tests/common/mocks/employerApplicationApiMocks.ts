import type { Page } from '@playwright/test';

import type {
  Assignee,
  EmployerApplication,
} from '../../../src/types/application';
import type HandlerEmployerApplication from '../../../src/types/HandlerEmployerApplication';
import type {
  CreateNotePayload,
  UpdateNotePayload,
} from '../../../src/types/note';
import type { TimelineItem } from '../../../src/types/timeline';
import { createPaginatedListResponse } from '../factories/pagination';
import { createAssigneeUser } from '../factories/user';
import {
  buildBackendUrlPattern,
  fulfillCorsJsonResponse,
  fulfillCorsPreflight,
  parseJsonRequestBody,
  registerBackendJsonRoute,
} from './corsRouteHelper';
import { mockApplicationNotesAndTimelineEndpoints } from './handlerNotesAndTimelineApiMocks';

export const EMPLOYER_PROCESSED_STATUSES = [
  'payment_review',
  'accepted_for_payment',
  'received_by_payment_system',
  'rejected',
  'cancelled',
];

export type MockEmployerApplicationsListOptions = {
  pendingResults?: EmployerApplication[];
  processedResults?: EmployerApplication[];
  paymentErrorResults?: EmployerApplication[];
  paymentReviewResults?: EmployerApplication[];
  onRequest?: (url: URL) => void;
};

const parseStatusParams = (url: URL): string[] => {
  const repeatedParams = url.searchParams.getAll('status');
  return repeatedParams.flatMap((value) =>
    value
      .split(',')
      .map((entry) => entry.trim())
      .filter(Boolean)
  );
};

export const mockEmployerApplicationsListEndpoint = async (
  page: Page,
  {
    pendingResults = [],
    processedResults = [],
    paymentErrorResults = [],
    paymentReviewResults,
    onRequest,
  }: MockEmployerApplicationsListOptions = {}
): Promise<void> => {
  await page.route(
    buildBackendUrlPattern('/v1/employerapplications/'),
    async (route) => {
      const request = route.request();
      if (request.method() === 'OPTIONS') {
        await fulfillCorsPreflight(route);
        return;
      }
      if (request.method() !== 'GET') {
        await route.fallback();
        return;
      }

      const requestUrl = new URL(request.url());
      onRequest?.(requestUrl);
      const requestedStatuses = parseStatusParams(requestUrl);

      let results = pendingResults;
      if (
        requestedStatuses.length === 1 &&
        requestedStatuses[0] === 'error_in_payment'
      ) {
        results = paymentErrorResults;
      } else if (
        paymentReviewResults &&
        requestedStatuses.length === 1 &&
        requestedStatuses[0] === 'payment_review'
      ) {
        results = paymentReviewResults;
      } else if (
        requestedStatuses.length > 0 &&
        requestedStatuses.every((status) =>
          EMPLOYER_PROCESSED_STATUSES.includes(status)
        )
      ) {
        results = processedResults.filter((app) =>
          requestedStatuses.includes(app.status)
        );
      } else if (requestedStatuses.length > 0) {
        results = pendingResults.filter((app) =>
          requestedStatuses.includes(app.status)
        );
      }

      await fulfillCorsJsonResponse(route, {
        status: 200,
        body: createPaginatedListResponse(results),
      });
    }
  );
};

export type EmployerDetailBundleController = {
  getApplication: () => HandlerEmployerApplication;
  setApplication: (next: HandlerEmployerApplication) => void;
};

export const mockEmployerApplicationDetailBundle = async (
  page: Page,
  {
    application,
    timelineItems = [],
    onNoteCreate,
    onNoteUpdate,
    onNoteDelete,
  }: {
    application: HandlerEmployerApplication;
    timelineItems?: TimelineItem[];
    onNoteCreate?: (payload: CreateNotePayload) => void;
    onNoteUpdate?: (noteId: string, payload: UpdateNotePayload) => void;
    onNoteDelete?: (noteId: string) => void;
  }
): Promise<EmployerDetailBundleController> => {
  let currentApplication = application;

  await page.route(
    buildBackendUrlPattern(`/v1/employerapplications/${application.id}/`),
    async (route) => {
      const request = route.request();
      if (request.method() === 'OPTIONS') {
        await fulfillCorsPreflight(route);
        return;
      }
      if (request.method() !== 'GET') {
        await route.fallback();
        return;
      }
      await fulfillCorsJsonResponse(route, {
        status: 200,
        body: currentApplication,
      });
    }
  );

  await mockApplicationNotesAndTimelineEndpoints(page, {
    applicationApiKind: 'employerapplications',
    applicationId: application.id,
    initialTimelineItems: timelineItems,
    onCreate: onNoteCreate,
    onUpdate: onNoteUpdate,
    onDelete: onNoteDelete,
  });

  return {
    getApplication: () => currentApplication,
    setApplication: (next) => {
      currentApplication = next;
    },
  };
};

export const mockEmployerApplicationNotFound = async (
  page: Page,
  applicationId: string
): Promise<void> => {
  await registerBackendJsonRoute(page, {
    pathPattern: buildBackendUrlPattern(
      `/v1/employerapplications/${applicationId}/`
    ),
    method: 'GET',
    status: 404,
    body: { detail: 'Not found.' },
  });
};

export const mockEmployerApplicationDecisionEndpoints = async (
  page: Page,
  detailController: EmployerDetailBundleController,
  {
    onAccept,
    onReject,
  }: {
    onAccept?: () => void;
    onReject?: (payload: { rejection_reason?: string }) => void;
  } = {}
): Promise<void> => {
  const applicationId = detailController.getApplication().id;

  await page.route(
    buildBackendUrlPattern(`/v1/employerapplications/${applicationId}/accept/`),
    async (route) => {
      if (route.request().method() === 'OPTIONS') {
        await fulfillCorsPreflight(route);
        return;
      }
      onAccept?.();
      const updated: HandlerEmployerApplication = {
        ...detailController.getApplication(),
        status: 'payment_review' as HandlerEmployerApplication['status'],
      };
      detailController.setApplication(updated);
      await fulfillCorsJsonResponse(route, { status: 200, body: updated });
    }
  );

  await page.route(
    buildBackendUrlPattern(`/v1/employerapplications/${applicationId}/reject/`),
    async (route) => {
      const request = route.request();
      if (request.method() === 'OPTIONS') {
        await fulfillCorsPreflight(route);
        return;
      }
      const payload = parseJsonRequestBody<{ rejection_reason?: string }>(
        request
      );
      onReject?.(payload);
      const updated: HandlerEmployerApplication = {
        ...detailController.getApplication(),
        status: 'rejected' as HandlerEmployerApplication['status'],
        rejection_reason:
          payload.rejection_reason as HandlerEmployerApplication['rejection_reason'],
      };
      detailController.setApplication(updated);
      await fulfillCorsJsonResponse(route, { status: 200, body: updated });
    }
  );
};

export const mockEmployerApplicationAssignmentEndpoints = async (
  page: Page,
  detailController: EmployerDetailBundleController,
  {
    assignStatus = 200,
    updatedAssignee = createAssigneeUser(),
    onAssign,
    onUnassign,
  }: {
    assignStatus?: number;
    updatedAssignee?: Assignee;
    onAssign?: (payload: { modified_at?: string }) => void;
    onUnassign?: (payload: { modified_at?: string }) => void;
  } = {}
): Promise<void> => {
  const applicationId = detailController.getApplication().id;

  await page.route(
    buildBackendUrlPattern(`/v1/employerapplications/${applicationId}/assign/`),
    async (route) => {
      const request = route.request();
      if (request.method() === 'OPTIONS') {
        await fulfillCorsPreflight(route);
        return;
      }
      const payload = parseJsonRequestBody<{ modified_at?: string }>(request);
      onAssign?.(payload);

      if (assignStatus === 409) {
        await fulfillCorsJsonResponse(route, {
          status: 409,
          body: { detail: 'Conflict' },
        });
        return;
      }

      const updated: HandlerEmployerApplication = {
        ...detailController.getApplication(),
        status: 'application_handling' as HandlerEmployerApplication['status'],
        assignee: updatedAssignee,
        modified_at: new Date().toISOString(),
      };
      detailController.setApplication(updated);
      await fulfillCorsJsonResponse(route, {
        status: assignStatus,
        body: updated,
      });
    }
  );

  await page.route(
    buildBackendUrlPattern(
      `/v1/employerapplications/${applicationId}/unassign/`
    ),
    async (route) => {
      const request = route.request();
      if (request.method() === 'OPTIONS') {
        await fulfillCorsPreflight(route);
        return;
      }
      const payload = parseJsonRequestBody<{ modified_at?: string }>(request);
      onUnassign?.(payload);

      const updated: HandlerEmployerApplication = {
        ...detailController.getApplication(),
        assignee: null,
        modified_at: new Date().toISOString(),
      };
      detailController.setApplication(updated);
      await fulfillCorsJsonResponse(route, { status: 200, body: updated });
    }
  );
};
