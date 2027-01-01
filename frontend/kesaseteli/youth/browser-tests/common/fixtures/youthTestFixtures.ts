import { type Page, expect, test as base } from '@playwright/test';

import {
  type BackendHandlerApi,
  createBackendHandlerApi,
} from '../e2e/backendHandlerApi';
import { escapeRegExp, MOCKED_BACKEND_ORIGIN } from '../mocks/corsRouteHelper';
import {
  mockSchoolsList,
  mockSummerVoucherConfiguration,
} from '../mocks/youthApiMocks';
import { AdditionalInfoPageModel } from '../page-models/AdditionalInfoPageModel';
import { ErrorPageModel } from '../page-models/ErrorPageModel';
import { HeaderNavigationModel } from '../page-models/HeaderNavigationModel';
import { NotificationPageModel } from '../page-models/NotificationPageModel';
import { ThankYouPageModel } from '../page-models/ThankYouPageModel';
import { YouthFormPageModel } from '../page-models/YouthFormPageModel';
import {
  acceptAllCookiesIfBannerVisible,
  preseedCookieConsentCookie,
} from './cookieConsentHelper';

export type YouthPageModelFixtures = {
  headerNavigation: HeaderNavigationModel;
  youthFormPage: YouthFormPageModel;
  thankYouPage: ThankYouPageModel;
  additionalInfoPage: AdditionalInfoPageModel;
  notificationPage: NotificationPageModel;
  errorPage: ErrorPageModel;
  failOnUncaughtPageErrors: void;
};

const baseWithPageModels = base.extend<YouthPageModelFixtures>({
  failOnUncaughtPageErrors: [
    async ({ page }, use) => {
      const uncaughtErrors: Error[] = [];
      const handlePageError = (error: Error): void => {
        uncaughtErrors.push(error);
      };
      page.on('pageerror', handlePageError);
      await use();
      page.off('pageerror', handlePageError);
      expect(
        uncaughtErrors,
        `Unexpected uncaught page errors: ${uncaughtErrors
          .map((error) => error.message)
          .join('; ')}`
      ).toEqual([]);
    },
    { auto: true },
  ],
  headerNavigation: async ({ page }, use) => {
    await use(new HeaderNavigationModel(page));
  },
  youthFormPage: async ({ page }, use) => {
    await use(new YouthFormPageModel(page));
  },
  thankYouPage: async ({ page }, use) => {
    await use(new ThankYouPageModel(page));
  },
  additionalInfoPage: async ({ page }, use) => {
    await use(new AdditionalInfoPageModel(page));
  },
  notificationPage: async ({ page }, use) => {
    await use(new NotificationPageModel(page));
  },
  errorPage: async ({ page }, use) => {
    await use(new ErrorPageModel(page));
  },
});

const ERROR_TOAST_SELECTOR =
  '.toast-container .toast [class*="Notification-module_error"], .toast-container .toast [class*="hds-notification--error"]';

const createUnmockedBackendGuard = async (page: Page): Promise<() => void> => {
  const unmockedRequests: string[] = [];
  await page.route(
    new RegExp(`^${escapeRegExp(MOCKED_BACKEND_ORIGIN)}/`),
    async (route) => {
      const request = route.request();
      unmockedRequests.push(`${request.method()} ${request.url()}`);
      await route.abort('failed');
    }
  );
  return () => {
    expect(
      unmockedRequests,
      `Unexpected unmocked backend requests:\n${unmockedRequests.join('\n')}`
    ).toEqual([]);
  };
};

export const youthTest = baseWithPageModels.extend<{
  preseedCookieConsent: boolean;
  seedCookieConsentFixture: void;
  allowUnexpectedErrorToasts: boolean;
  failOnUnexpectedErrorToasts: void;
  defaultYouthMocks: void;
}>({
  preseedCookieConsent: [true, { option: true }],
  seedCookieConsentFixture: [
    async ({ context, preseedCookieConsent }, use) => {
      if (preseedCookieConsent) {
        await preseedCookieConsentCookie(context);
      }
      await use();
    },
    { auto: true },
  ],
  allowUnexpectedErrorToasts: [false, { option: true }],
  failOnUnexpectedErrorToasts: [
    async ({ page, allowUnexpectedErrorToasts }, use) => {
      if (allowUnexpectedErrorToasts) {
        await use();
        return;
      }

      const unexpectedErrorToasts: string[] = [];
      await page.exposeFunction(
        'recordUnexpectedYouthErrorToast',
        (toastText: string) => {
          const normalized = toastText.trim();
          if (normalized && !unexpectedErrorToasts.includes(normalized)) {
            unexpectedErrorToasts.push(normalized);
          }
        }
      );

      await page.addInitScript((selector: string) => {
        const recordExisting = (): void => {
          document.querySelectorAll(selector).forEach((element) => {
            const text = element.textContent?.trim();
            if (text) {
              (
                window as unknown as {
                  recordUnexpectedYouthErrorToast?: (msg: string) => void;
                }
              ).recordUnexpectedYouthErrorToast?.(text);
            }
          });
        };

        const startObserving = (): void => {
          recordExisting();
          const observer = new MutationObserver(() => {
            recordExisting();
          });
          if (document.body) {
            observer.observe(document.body, {
              childList: true,
              subtree: true,
            });
          }
        };

        if (document.readyState === 'loading') {
          document.addEventListener('DOMContentLoaded', startObserving, {
            once: true,
          });
        } else {
          startObserving();
        }
      }, ERROR_TOAST_SELECTOR);

      await use();

      expect(
        unexpectedErrorToasts,
        `Unexpected error toasts:\n${unexpectedErrorToasts.join('\n')}`
      ).toEqual([]);
    },
    { auto: true },
  ],
  defaultYouthMocks: [
    async ({ page }, use) => {
      const assertNoUnmockedBackendRequests = await createUnmockedBackendGuard(
        page
      );
      await mockSummerVoucherConfiguration(page);
      await mockSchoolsList(page);
      await use();
      assertNoUnmockedBackendRequests();
    },
    { auto: true },
  ],
});

export const realBackendE2eTest = baseWithPageModels.extend<{
  acceptCookieBannerIfVisible: () => Promise<void>;
  backendHandlerApi: BackendHandlerApi;
}>({
  acceptCookieBannerIfVisible: async ({ page }, use) => {
    await use(() => acceptAllCookiesIfBannerVisible(page));
  },
  // eslint-disable-next-line no-empty-pattern
  backendHandlerApi: async ({}, use) => {
    const backendUrl =
      process.env.NEXT_PUBLIC_BACKEND_URL ?? 'https://localhost:8000';
    const api = await createBackendHandlerApi(backendUrl);
    try {
      await use(api);
    } finally {
      await api.dispose();
    }
  },
});

export { expect };
