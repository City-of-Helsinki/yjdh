import type { BrowserContext, Page } from '@playwright/test';

export const COOKIE_CONSENT_COOKIE_NAME = 'helfi-cookie-consents';

export type StoredCookieConsentPayload = {
  groups?: Record<
    string,
    {
      checksum?: string;
      timestamp?: number;
    }
  >;
};

export const parseCookieConsentCookie = async (
  context: BrowserContext
): Promise<StoredCookieConsentPayload | null> => {
  const cookies = await context.cookies();
  const consentCookie = cookies.find(
    (cookie) => cookie.name === COOKIE_CONSENT_COOKIE_NAME
  );

  if (!consentCookie?.value) {
    return null;
  }

  return JSON.parse(
    decodeURIComponent(consentCookie.value)
  ) as StoredCookieConsentPayload;
};

/**
 * Accepts all cookies in the HDS cookie consent banner if visible during
 * real-backend E2E runs (when the external stack enables Matomo or
 * `NEXT_PUBLIC_SHOW_COOKIE_BANNER=1`).
 */
export const acceptAllCookiesIfBannerVisible = async (
  page: Page
): Promise<void> => {
  const acceptAllButton = page.getByRole('button', {
    name: /hyväksy kaikki evästeet/i,
  });

  if (await acceptAllButton.isVisible({ timeout: 2000 }).catch(() => false)) {
    await acceptAllButton.click();
  }
};
