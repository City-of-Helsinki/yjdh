import {
  type APIRequestContext,
  request as playwrightRequest,
} from '@playwright/test';
import { createHmac } from 'node:crypto';

export type BrowserTestRole = 'handler' | 'approver' | 'non_staff';

export type BrowserTestJwtLoginResponse = {
  id: number;
  username: string;
  is_staff: boolean;
  is_approver: boolean;
};

export type JwtHandlerYouthApplicationRecord = {
  id: string;
  status: string;
  summer_voucher_serial_number?: string | null;
  handler?: number | null;
  handled_at?: string | null;
  encrypted_original_vtj_json?: Record<string, unknown> | null;
  encrypted_handler_vtj_json?: Record<string, unknown> | null;
};

export type JwtAuthenticatedHandlerApi = {
  getApplication: (
    applicationId: string
  ) => Promise<JwtHandlerYouthApplicationRecord>;
  acceptApplication: (applicationId: string) => Promise<void>;
  rejectApplication: (applicationId: string) => Promise<void>;
  dispose: () => Promise<void>;
};

const BROWSER_TESTS_JWT_ISSUER = 'kesaseteli-browser-tests';
const BROWSER_TESTS_JWT_AUDIENCE = 'kesaseteli-api';
const MIN_SECRET_LENGTH = 32;

const base64UrlEncode = (value: string | Buffer): string =>
  Buffer.from(value)
    .toString('base64')
    .replace(/\+/g, '-')
    .replace(/\//g, '_')
    .replace(/=+$/g, '');

export const getBrowserTestJwtSecret = (): string =>
  process.env.BROWSER_TESTS_JWT_SIGN_SECRET ?? '';

export const isBrowserTestJwtConfigured = (): boolean =>
  getBrowserTestJwtSecret().length >= MIN_SECRET_LENGTH;

/**
 * Sign a short-lived HS256 JWT in Playwright's Node.js process using Node's
 * built-in `node:crypto` (zero external dependencies, never exposed to browser JS).
 */
export const signBrowserTestJwt = ({
  secret,
  role,
  subject = 'playwright-e2e',
  ttlSeconds = 60,
}: {
  secret: string;
  role: BrowserTestRole;
  subject?: string;
  ttlSeconds?: number;
}): string => {
  if (secret.length < MIN_SECRET_LENGTH) {
    throw new Error(
      `BROWSER_TESTS_JWT_SIGN_SECRET must be at least ${MIN_SECRET_LENGTH} characters.`
    );
  }
  const nowSeconds = Math.floor(Date.now() / 1000);
  const header = base64UrlEncode(JSON.stringify({ alg: 'HS256', typ: 'JWT' }));
  const payload = base64UrlEncode(
    JSON.stringify({
      iss: BROWSER_TESTS_JWT_ISSUER,
      aud: BROWSER_TESTS_JWT_AUDIENCE,
      sub: subject,
      role,
      iat: nowSeconds,
      exp: nowSeconds + ttlSeconds,
    })
  );
  const signingInput = `${header}.${payload}`;
  const signature = base64UrlEncode(
    createHmac('sha256', secret).update(signingInput).digest()
  );
  return `${signingInput}.${signature}`;
};

/**
 * Exchange a short-lived HS256 JWT for a least-privilege Django session cookie
 * + CSRF cookie on either an isolated `APIRequestContext` or a Playwright
 * `BrowserContext`'s `context.request` (sharing cookies with browser pages).
 */
export const authenticateContextWithBrowserTestJwt = async (
  requestContext: APIRequestContext,
  backendBaseUrl: string,
  role: BrowserTestRole,
  secret: string = getBrowserTestJwtSecret()
): Promise<BrowserTestJwtLoginResponse> => {
  const normalizedBaseUrl = backendBaseUrl.replace(/\/$/, '');
  const token = signBrowserTestJwt({ secret, role });
  const response = await requestContext.post(
    `${normalizedBaseUrl}/test-auth/jwt-login/`,
    {
      headers: {
        Authorization: `Bearer ${token}`,
      },
    }
  );
  if (!response.ok()) {
    const body = await response.text().catch(() => '');
    throw new Error(
      `POST ${normalizedBaseUrl}/test-auth/jwt-login/ failed with HTTP ${response.status()}: ${body.slice(
        0,
        300
      )}`
    );
  }
  return (await response.json()) as BrowserTestJwtLoginResponse;
};

const getCsrfTokenFromStorageState = async (
  apiContext: APIRequestContext
): Promise<string> => {
  const storageState = await apiContext.storageState();
  const csrfCookie = storageState.cookies.find(
    (cookie) => cookie.name === 'yjdhcsrftoken' || cookie.name === 'csrftoken'
  );
  return csrfCookie?.value ?? '';
};

/**
 * Isolated Playwright `APIRequestContext` authenticated as the least-privilege
 * `e2e_handler` user via `POST /test-auth/jwt-login/`.
 */
export const createJwtAuthenticatedHandlerApi = async (
  backendBaseUrl: string,
  secret: string = getBrowserTestJwtSecret()
): Promise<JwtAuthenticatedHandlerApi> => {
  const normalizedBaseUrl = backendBaseUrl.replace(/\/$/, '');
  const apiContext = await playwrightRequest.newContext({
    baseURL: normalizedBaseUrl,
    ignoreHTTPSErrors: true,
  });

  try {
    await authenticateContextWithBrowserTestJwt(
      apiContext,
      normalizedBaseUrl,
      'handler',
      secret
    );
  } catch (error) {
    await apiContext.dispose();
    throw error;
  }

  const getApplication = async (
    applicationId: string
  ): Promise<JwtHandlerYouthApplicationRecord> => {
    const response = await apiContext.get(
      `/v1/youthapplications/${applicationId}/`,
      {
        headers: {
          Accept: 'application/json',
        },
      }
    );
    if (!response.ok()) {
      const body = await response.text().catch(() => '');
      throw new Error(
        `GET /v1/youthapplications/${applicationId}/ failed with HTTP ${response.status()}: ${body}`
      );
    }
    return (await response.json()) as JwtHandlerYouthApplicationRecord;
  };

  const patchAction = async (
    applicationId: string,
    action: 'accept' | 'reject'
  ): Promise<void> => {
    const currentApp = await getApplication(applicationId);
    const csrfToken = await getCsrfTokenFromStorageState(apiContext);
    const response = await apiContext.patch(
      `/v1/youthapplications/${applicationId}/${action}/`,
      {
        headers: {
          Accept: 'application/json',
          'content-type': 'application/json',
          'x-csrftoken': csrfToken,
          referer: `${normalizedBaseUrl}/`,
        },
        data: {
          encrypted_handler_vtj_json:
            currentApp.encrypted_handler_vtj_json ??
            currentApp.encrypted_original_vtj_json ??
            {},
        },
      }
    );
    if (!response.ok()) {
      const body = await response.text().catch(() => '');
      throw new Error(
        `PATCH /v1/youthapplications/${applicationId}/${action}/ failed with HTTP ${response.status()}: ${body}`
      );
    }
  };

  return {
    getApplication,
    acceptApplication: (applicationId: string) =>
      patchAction(applicationId, 'accept'),
    rejectApplication: (applicationId: string) =>
      patchAction(applicationId, 'reject'),
    dispose: () => apiContext.dispose(),
  };
};
