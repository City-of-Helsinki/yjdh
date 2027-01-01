import type { Page, Request, Route } from '@playwright/test';

export const MOCKED_BACKEND_ORIGIN =
  process.env.NEXT_PUBLIC_BACKEND_URL ?? 'http://localhost:8000';

export const DEFAULT_MOCKED_APP_ORIGIN = `http://localhost:${
  process.env.PLAYWRIGHT_MOCKED_PORT ?? '3001'
}`;

const buildCorsHeaders = (request: Request): Record<string, string> => ({
  'access-control-allow-origin':
    request.headers().origin || DEFAULT_MOCKED_APP_ORIGIN,
  'access-control-allow-credentials': 'true',
  'access-control-allow-methods': 'GET, POST, PUT, PATCH, DELETE, OPTIONS',
  'access-control-allow-headers':
    request.headers()['access-control-request-headers'] ||
    'content-type, accept-language, x-csrftoken',
  vary: 'Origin',
});

export const fulfillCorsPreflight = async (route: Route): Promise<void> => {
  await route.fulfill({
    status: 204,
    headers: buildCorsHeaders(route.request()),
  });
};

export const fulfillCorsJsonResponse = async (
  route: Route,
  {
    status = 200,
    body,
  }: {
    status?: number;
    body?: unknown;
  }
): Promise<void> => {
  const request = route.request();
  if (request.method() === 'OPTIONS') {
    await fulfillCorsPreflight(route);
    return;
  }

  const headers = buildCorsHeaders(request);
  if (status === 204 || body === undefined) {
    await route.fulfill({ status, headers });
    return;
  }

  await route.fulfill({
    status,
    headers: {
      ...headers,
      'content-type': 'application/json',
    },
    body: JSON.stringify(body),
  });
};

export const fulfillCorsBinaryResponse = async (
  route: Route,
  {
    status = 200,
    body,
    contentType = 'application/pdf',
    extraHeaders = {},
  }: {
    status?: number;
    body: Buffer;
    contentType?: string;
    extraHeaders?: Record<string, string>;
  }
): Promise<void> => {
  const request = route.request();
  if (request.method() === 'OPTIONS') {
    await fulfillCorsPreflight(route);
    return;
  }

  await route.fulfill({
    status,
    headers: {
      ...buildCorsHeaders(request),
      'content-type': contentType,
      ...extraHeaders,
    },
    body,
  });
};

export const parseJsonRequestBody = <TPayload = Record<string, unknown>>(
  request: Request
): TPayload => {
  const rawBody = request.postData();
  if (!rawBody) {
    return {} as TPayload;
  }
  return JSON.parse(rawBody) as TPayload;
};

export const escapeRegExp = (value: string): string =>
  value.replace(/[$()*+.?[\\\]^{|}]/g, '\\$&');

export const buildBackendUrlPattern = (
  pathPrefix: string,
  allowQueryString = true
): RegExp => {
  const escapedOrigin = escapeRegExp(MOCKED_BACKEND_ORIGIN);
  const escapedPath = escapeRegExp(pathPrefix);
  return allowQueryString
    ? new RegExp(`^${escapedOrigin}${escapedPath}(?:\\?.*)?$`)
    : new RegExp(`^${escapedOrigin}${escapedPath}$`);
};

export type RegisterBackendJsonRouteOptions = {
  pathPattern: RegExp;
  method?: string;
  status?: number;
  body?: unknown;
  onRequest?: (request: Request) => void;
};

export const registerBackendJsonRoute = async (
  page: Page,
  {
    pathPattern,
    method,
    status = 200,
    body,
    onRequest,
  }: RegisterBackendJsonRouteOptions
): Promise<void> => {
  await page.route(pathPattern, async (route) => {
    const request = route.request();
    if (request.method() === 'OPTIONS') {
      await fulfillCorsPreflight(route);
      return;
    }
    if (method && request.method().toUpperCase() !== method.toUpperCase()) {
      await route.fallback();
      return;
    }
    onRequest?.(request);
    await fulfillCorsJsonResponse(route, { status, body });
  });
};
