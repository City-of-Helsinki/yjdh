import { request as playwrightRequest } from '@playwright/test';

export type PublicYouthApplicationStatus = {
  status: string;
};

export type PublicYouthApi = {
  getApplicationStatus: (
    applicationId: string
  ) => Promise<PublicYouthApplicationStatus>;
  dispose: () => Promise<void>;
};

/**
 * Strictly unprivileged Playwright `APIRequestContext` for public, non-PII
 * Youth application endpoints (`GET /v1/youthapplications/:id/status/`).
 *
 * Real-backend Youth E2E tests never authenticate as a handler or admin user.
 */
export const createPublicYouthApi = async (
  backendBaseUrl: string
): Promise<PublicYouthApi> => {
  const normalizedBaseUrl = backendBaseUrl.replace(/\/$/, '');
  const apiContext = await playwrightRequest.newContext({
    baseURL: normalizedBaseUrl,
    ignoreHTTPSErrors: true,
  });

  const getApplicationStatus = async (
    applicationId: string
  ): Promise<PublicYouthApplicationStatus> => {
    const response = await apiContext.get(
      `/v1/youthapplications/${applicationId}/status/`
    );
    if (!response.ok()) {
      const body = await response.text().catch(() => '');
      throw new Error(
        `GET /v1/youthapplications/${applicationId}/status/ failed with HTTP ${response.status()}: ${body}`
      );
    }
    return (await response.json()) as PublicYouthApplicationStatus;
  };

  return {
    getApplicationStatus,
    dispose: () => apiContext.dispose(),
  };
};
