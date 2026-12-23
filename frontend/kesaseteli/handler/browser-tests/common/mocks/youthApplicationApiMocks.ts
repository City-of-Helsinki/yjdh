import type ActivatedYouthApplication from '@frontend/kesaseteli-shared/src/types/activated-youth-application';
import type SummerVoucherConfiguration from '@frontend/kesaseteli-shared/src/types/summer-voucher-configuration';
import type { Page } from '@playwright/test';

import type { YouthApplication } from '../../../src/types/application';
import type { TimelineItem } from '../../../src/types/timeline';
import { createPaginatedListResponse } from '../data/userAndDashboardFactories';
import { createSummerVoucherConfigurationResponse } from '../data/youthApplicationFactories';
import {
  buildBackendUrlPattern,
  fulfillCorsJsonResponse,
  fulfillCorsPreflight,
  registerBackendJsonRoute,
} from './corsRouteHelper';
import { mockApplicationNotesAndTimelineEndpoints } from './handlerNotesAndTimelineApiMocks';

const YOUTH_PROCESSED_STATUSES = new Set(['accepted', 'rejected']);

export const mockYouthApplicationsListEndpoint = async (
  page: Page,
  {
    pendingResults = [],
    processedResults = [],
    onRequest,
  }: {
    pendingResults?: YouthApplication[];
    processedResults?: YouthApplication[];
    onRequest?: (url: URL) => void;
  } = {}
): Promise<void> => {
  await page.route(
    buildBackendUrlPattern('/v1/youthapplications/'),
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
      const requestedStatuses = requestUrl.searchParams
        .getAll('status')
        .flatMap((value) =>
          value
            .split(',')
            .map((entry) => entry.trim())
            .filter(Boolean)
        );

      let results = pendingResults;
      if (
        requestedStatuses.length > 0 &&
        requestedStatuses.every((status) =>
          YOUTH_PROCESSED_STATUSES.has(status)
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

export const mockYouthApplicationDetailBundle = async (
  page: Page,
  {
    application,
    timelineItems = [],
    configurations = createSummerVoucherConfigurationResponse(),
  }: {
    application: ActivatedYouthApplication;
    timelineItems?: TimelineItem[];
    configurations?: SummerVoucherConfiguration[];
  }
): Promise<void> => {
  await registerBackendJsonRoute(page, {
    pathPattern: buildBackendUrlPattern(
      `/v1/youthapplications/${application.id}/`
    ),
    method: 'GET',
    body: application,
  });

  await registerBackendJsonRoute(page, {
    pathPattern: buildBackendUrlPattern('/v1/summer_voucher_configuration/'),
    method: 'GET',
    body: configurations,
  });

  await mockApplicationNotesAndTimelineEndpoints(page, {
    applicationApiKind: 'youthapplications',
    applicationId: application.id,
    initialTimelineItems: timelineItems,
  });
};

export const mockYouthApplicationNotFound = async (
  page: Page,
  applicationId: string
): Promise<void> => {
  await registerBackendJsonRoute(page, {
    pathPattern: buildBackendUrlPattern(
      `/v1/youthapplications/${applicationId}/`
    ),
    method: 'GET',
    status: 404,
    body: { detail: 'Not found.' },
  });
};
