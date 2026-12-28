import type { Page } from '@playwright/test';

import type { HandlerNote } from '../../../src/types/note';
import {
  escapeRegExp,
  fulfillCorsJsonResponse,
  fulfillCorsPreflight,
  MOCKED_BACKEND_ORIGIN,
} from './corsRouteHelper';

const buildHandlerNotesPathRegex = (suffix: string): RegExp =>
  new RegExp(
    `^${escapeRegExp(MOCKED_BACKEND_ORIGIN)}/v1/handlernotes/([^/]+)/${suffix}$`
  );

export const mockDefaultEmptyUnreadMessagesCounts = async (
  page: Page
): Promise<void> => {
  const pattern = buildHandlerNotesPathRegex('unread-messages-count/');
  await page.route(pattern, async (route) => {
    const request = route.request();
    if (request.method() === 'OPTIONS') {
      await fulfillCorsPreflight(route);
      return;
    }
    await fulfillCorsJsonResponse(route, { status: 200, body: { count: 0 } });
  });
};

export const mockUnreadMessagesCounts = async (
  page: Page,
  countsByApplicationId: Record<string, number>
): Promise<void> => {
  const pattern = buildHandlerNotesPathRegex('unread-messages-count/');
  await page.route(pattern, async (route) => {
    const request = route.request();
    if (request.method() === 'OPTIONS') {
      await fulfillCorsPreflight(route);
      return;
    }
    const match = request.url().match(pattern);
    const applicationId = match?.[1] ?? '';
    await fulfillCorsJsonResponse(route, {
      status: 200,
      body: { count: countsByApplicationId[applicationId] ?? 0 },
    });
  });
};

export const mockExternalMessages = async (
  page: Page,
  messagesByApplicationId: Record<string, HandlerNote[]> = {}
): Promise<void> => {
  const pattern = buildHandlerNotesPathRegex('external-messages/');
  await page.route(pattern, async (route) => {
    const request = route.request();
    if (request.method() === 'OPTIONS') {
      await fulfillCorsPreflight(route);
      return;
    }
    const match = request.url().match(pattern);
    const applicationId = match?.[1] ?? '';
    await fulfillCorsJsonResponse(route, {
      status: 200,
      body: messagesByApplicationId[applicationId] ?? [],
    });
  });
};

export const mockExternalMessagesNotFound = async (
  page: Page,
  applicationId?: string
): Promise<void> => {
  const pattern = applicationId
    ? new RegExp(
        `^${escapeRegExp(MOCKED_BACKEND_ORIGIN)}/v1/handlernotes/${escapeRegExp(
          applicationId
        )}/external-messages/$`
      )
    : buildHandlerNotesPathRegex('external-messages/');
  await page.route(pattern, async (route) => {
    const request = route.request();
    if (request.method() === 'OPTIONS') {
      await fulfillCorsPreflight(route);
      return;
    }
    await fulfillCorsJsonResponse(route, {
      status: 404,
      body: { detail: 'Not found.' },
    });
  });
};

export const mockMarkMessagesRead = async (
  page: Page,
  onMarkRead?: (applicationId: string) => void
): Promise<void> => {
  const pattern = buildHandlerNotesPathRegex('mark-read/');
  await page.route(pattern, async (route) => {
    const request = route.request();
    if (request.method() === 'OPTIONS') {
      await fulfillCorsPreflight(route);
      return;
    }
    const match = request.url().match(pattern);
    const applicationId = match?.[1] ?? '';
    onMarkRead?.(applicationId);
    await fulfillCorsJsonResponse(route, { status: 204 });
  });
};
