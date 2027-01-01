import { type BrowserContext, type Page } from '@playwright/test';
import getRequiredYouthCookieGroups from 'kesaseteli/youth/utils/get-required-youth-cookie-groups';
import { createHash } from 'node:crypto';
import { getDefaultKesaseteliOptionalGroups } from 'shared/utils/cookieConsentSettings';

import { DEFAULT_MOCKED_APP_ORIGIN } from '../mocks/corsRouteHelper';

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

const computeHdsGroupChecksum = (group: unknown): string =>
  createHash('sha1').update(JSON.stringify(group)).digest('hex').slice(0, 8);

const buildYouthConsentChecksums = (
  hostname: string
): Record<string, string> => {
  // Replace SSR fallback host with the actual test origin hostname so checksums
  // match what hds-react computes in the browser (`window.location.hostname`).
  const replaceHost = <T>(value: T): T =>
    JSON.parse(
      JSON.stringify(value).replaceAll('nuortenkesaseteli.hel.fi', hostname)
    ) as T;

  const requiredGroups = replaceHost(getRequiredYouthCookieGroups());
  const optionalGroups = getDefaultKesaseteliOptionalGroups(hostname);

  return Object.fromEntries(
    [...requiredGroups, ...optionalGroups].map((group) => [
      group.groupId,
      computeHdsGroupChecksum(group),
    ])
  );
};

/**
 * Pre-seeds the `helfi-cookie-consents` cookie so tests outside
 * `cookieConsent.spec.ts` run without the cookie consent overlay obscuring
 * page content when `NEXT_PUBLIC_SHOW_COOKIE_BANNER=1`.
 */
export const preseedCookieConsentCookie = async (
  context: BrowserContext,
  url: string = DEFAULT_MOCKED_APP_ORIGIN
): Promise<void> => {
  const { hostname } = new URL(url);
  const checksums = buildYouthConsentChecksums(hostname);
  const now = Date.now();
  const groups = Object.fromEntries(
    Object.entries(checksums).map(([groupId, checksum]) => [
      groupId,
      { checksum, timestamp: now },
    ])
  );
  const value = encodeURIComponent(JSON.stringify({ groups }));

  await context.addCookies([
    {
      name: COOKIE_CONSENT_COOKIE_NAME,
      value,
      url,
    },
  ]);
};

/**
 * Accepts all cookies in the HDS cookie consent banner if visible during
 * real-backend E2E runs (when `.env.kesaseteli-youth` enables Matomo or
 * `NEXT_PUBLIC_SHOW_COOKIE_BANNER=1`).
 */
export const acceptAllCookiesIfBannerVisible = async (
  page: Page
): Promise<void> => {
  const acceptAllButton = page.getByRole('button', {
    name: /hyväksy kaikki evästeet|godkänn alla kakor|accept all cookies/i,
  });

  if (await acceptAllButton.isVisible({ timeout: 2000 }).catch(() => false)) {
    await acceptAllButton.click();
  }
};
