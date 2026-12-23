import type { Page } from '@playwright/test';

import type { ApproverBulkActionResult } from '../../../src/types/application';
import {
  buildBackendUrlPattern,
  fulfillCorsJsonResponse,
  fulfillCorsPreflight,
  parseJsonRequestBody,
} from './corsRouteHelper';

type BulkIdsPayload = { application_ids: string[] };
type BulkRejectPayload = {
  application_ids: string[];
  rejection_reason: string;
};

const createSuccessfulBulkResult = (
  applicationIds: string[]
): ApproverBulkActionResult => ({
  successful_ids: applicationIds,
  failed_ids: [],
});

export const mockApproverBulkActionEndpoints = async (
  page: Page,
  {
    onAcceptForPayment,
    onReject,
    onReturnToHandler,
    onReturnToReview,
  }: {
    onAcceptForPayment?: (payload: BulkIdsPayload) => void;
    onReject?: (payload: BulkRejectPayload) => void;
    onReturnToHandler?: (payload: BulkIdsPayload) => void;
    onReturnToReview?: (payload: BulkIdsPayload) => void;
  } = {}
): Promise<void> => {
  await page.route(
    buildBackendUrlPattern('/v1/employerapplications/accept_for_payment/'),
    async (route) => {
      if (route.request().method() === 'OPTIONS') {
        await fulfillCorsPreflight(route);
        return;
      }
      const payload = parseJsonRequestBody<BulkIdsPayload>(route.request());
      onAcceptForPayment?.(payload);
      await fulfillCorsJsonResponse(route, {
        status: 200,
        body: createSuccessfulBulkResult(payload.application_ids),
      });
    }
  );

  await page.route(
    buildBackendUrlPattern('/v1/employerapplications/approver_reject/'),
    async (route) => {
      if (route.request().method() === 'OPTIONS') {
        await fulfillCorsPreflight(route);
        return;
      }
      const payload = parseJsonRequestBody<BulkRejectPayload>(route.request());
      onReject?.(payload);
      await fulfillCorsJsonResponse(route, {
        status: 200,
        body: createSuccessfulBulkResult(payload.application_ids),
      });
    }
  );

  await page.route(
    buildBackendUrlPattern('/v1/employerapplications/return_to_handler_queue/'),
    async (route) => {
      if (route.request().method() === 'OPTIONS') {
        await fulfillCorsPreflight(route);
        return;
      }
      const payload = parseJsonRequestBody<BulkIdsPayload>(route.request());
      onReturnToHandler?.(payload);
      await fulfillCorsJsonResponse(route, {
        status: 200,
        body: createSuccessfulBulkResult(payload.application_ids),
      });
    }
  );

  await page.route(
    buildBackendUrlPattern(
      '/v1/employerapplications/return_to_payment_review/'
    ),
    async (route) => {
      if (route.request().method() === 'OPTIONS') {
        await fulfillCorsPreflight(route);
        return;
      }
      const payload = parseJsonRequestBody<BulkIdsPayload>(route.request());
      onReturnToReview?.(payload);
      await fulfillCorsJsonResponse(route, {
        status: 200,
        body: createSuccessfulBulkResult(payload.application_ids),
      });
    }
  );
};
