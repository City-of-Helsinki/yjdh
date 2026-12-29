import {
  type APIRequestContext,
  request as playwrightRequest,
} from '@playwright/test';

export type BackendYouthApplicationRecord = {
  id: string;
  status: string;
  first_name: string;
  last_name: string;
  social_security_number: string;
  postcode: string;
  school: string;
  is_unlisted_school: boolean;
  phone_number: string;
  email: string;
  language: string;
  target_group: string;
  summer_voucher_serial_number?: string | null;
  additional_info_user_reasons?: string[] | null;
  additional_info_description?: string | null;
  handler?: number | null;
  handled_at?: string | null;
  encrypted_original_vtj_json?: Record<string, unknown> | null;
  encrypted_handler_vtj_json?: Record<string, unknown> | null;
};

export type BackendHandlerApi = {
  getApplication: (
    applicationId: string
  ) => Promise<BackendYouthApplicationRecord>;
  acceptApplication: (applicationId: string) => Promise<void>;
  rejectApplication: (applicationId: string) => Promise<void>;
  dispose: () => Promise<void>;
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
 * Isolated Playwright `APIRequestContext` authenticated as a mock staff handler
 * against Django's mock ADFS callback (`/oauth2/callback?code=mock_adfs_code`).
 *
 * Used by real-backend E2E lifecycle tests to inspect backend-computed fields
 * and execute `PATCH /v1/youthapplications/:id/accept|reject/` without ever
 * opening or depending on Handler UI's browser DOM.
 */
export const createBackendHandlerApi = async (
  backendBaseUrl: string
): Promise<BackendHandlerApi> => {
  const normalizedBaseUrl = backendBaseUrl.replace(/\/$/, '');
  const apiContext = await playwrightRequest.newContext({
    baseURL: normalizedBaseUrl,
    ignoreHTTPSErrors: true,
  });

  // Authenticate via Django's MockOAuth2CallbackView (requires NEXT_PUBLIC_MOCK_FLAG=True).
  const loginResponse = await apiContext.get(
    '/oauth2/callback?code=mock_adfs_code&next=/v1/users/me/',
    { maxRedirects: 0 }
  );
  if (![200, 302].includes(loginResponse.status())) {
    const body = await loginResponse.text().catch(() => '');
    await apiContext.dispose();
    throw new Error(
      `Mock ADFS login failed with HTTP ${loginResponse.status()} at ${normalizedBaseUrl}/oauth2/callback. ` +
        `Ensure Django backend is running with NEXT_PUBLIC_MOCK_FLAG=True. Body: ${body.slice(
          0,
          300
        )}`
    );
  }

  // Trigger a lightweight authenticated GET to ensure the CSRF cookie is set.
  const meResponse = await apiContext.get('/v1/users/me/');
  if (!meResponse.ok()) {
    const body = await meResponse.text().catch(() => '');
    await apiContext.dispose();
    throw new Error(
      `Authenticated handler session check (/v1/users/me/) failed with HTTP ${meResponse.status()}. Body: ${body.slice(
        0,
        300
      )}`
    );
  }

  const getApplication = async (
    applicationId: string
  ): Promise<BackendYouthApplicationRecord> => {
    const response = await apiContext.get(
      `/v1/youthapplications/${applicationId}/`
    );
    if (!response.ok()) {
      const body = await response.text().catch(() => '');
      throw new Error(
        `GET /v1/youthapplications/${applicationId}/ failed with HTTP ${response.status()}: ${body}`
      );
    }
    return (await response.json()) as BackendYouthApplicationRecord;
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
