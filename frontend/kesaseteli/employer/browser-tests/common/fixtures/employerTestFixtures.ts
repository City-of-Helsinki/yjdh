import { type Page, expect, test as base } from '@playwright/test';

import {
  mockAuthenticatedEmployerSession,
  mockCompanyResponse,
  mockNoOrganisationCompanyResponse,
  mockOfficesResponse,
  mockUnauthenticatedSession,
} from '../mocks/authApiMocks';
import { escapeRegExp, MOCKED_BACKEND_ORIGIN } from '../mocks/corsRouteHelper';
import { mockDefaultEmptyUnreadMessagesCounts } from '../mocks/externalMessagesApiMocks';
import { mockJobTypes } from '../mocks/wizardApiMocks';
import { ConfirmDialogModel } from '../page-models/ConfirmDialogModel';
import { DashboardPageModel } from '../page-models/DashboardPageModel';
import { EmployerApplicationDetailPageModel } from '../page-models/EmployerApplicationDetailPageModel';
import { HeaderNavigationModel } from '../page-models/HeaderNavigationModel';
import { LoginPageModel } from '../page-models/LoginPageModel';
import { NoOrganisationPageModel } from '../page-models/NoOrganisationPageModel';
import { ThankYouPageModel } from '../page-models/ThankYouPageModel';
import { WizardShellPageModel } from '../page-models/WizardShellPageModel';
import { WizardStep1PageModel } from '../page-models/WizardStep1PageModel';
import { WizardStep2SummaryPageModel } from '../page-models/WizardStep2SummaryPageModel';
import {
  acceptAllCookiesIfBannerVisible,
  preseedCookieConsentCookie,
} from './cookieConsentHelper';

export type EmployerPageModelFixtures = {
  headerNavigation: HeaderNavigationModel;
  loginPage: LoginPageModel;
  noOrganisationPage: NoOrganisationPageModel;
  dashboardPage: DashboardPageModel;
  wizardShell: WizardShellPageModel;
  wizardStep1: WizardStep1PageModel;
  wizardStep2: WizardStep2SummaryPageModel;
  thankYouPage: ThankYouPageModel;
  applicationDetailPage: EmployerApplicationDetailPageModel;
  confirmDialog: ConfirmDialogModel;
  allowAbortRouteChangeError: boolean;
  failOnUncaughtPageErrors: void;
};

const baseWithPageModels = base.extend<EmployerPageModelFixtures>({
  allowAbortRouteChangeError: [false, { option: true }],
  failOnUncaughtPageErrors: [
    async ({ page, allowAbortRouteChangeError }, use) => {
      const uncaughtErrors: Error[] = [];
      const handlePageError = (error: Error): void => {
        if (
          allowAbortRouteChangeError &&
          /abort route change/i.test(error.message)
        ) {
          return;
        }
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
  loginPage: async ({ page }, use) => {
    await use(new LoginPageModel(page));
  },
  noOrganisationPage: async ({ page }, use) => {
    await use(new NoOrganisationPageModel(page));
  },
  dashboardPage: async ({ page }, use) => {
    await use(new DashboardPageModel(page));
  },
  wizardShell: async ({ page }, use) => {
    await use(new WizardShellPageModel(page));
  },
  wizardStep1: async ({ page }, use) => {
    await use(new WizardStep1PageModel(page));
  },
  wizardStep2: async ({ page }, use) => {
    await use(new WizardStep2SummaryPageModel(page));
  },
  thankYouPage: async ({ page }, use) => {
    await use(new ThankYouPageModel(page));
  },
  applicationDetailPage: async ({ page }, use) => {
    await use(new EmployerApplicationDetailPageModel(page));
  },
  confirmDialog: async ({ page }, use) => {
    await use(new ConfirmDialogModel(page));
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

const mockedBase = baseWithPageModels.extend<{
  preseedCookieConsent: boolean;
  seedCookieConsentFixture: void;
  allowUnexpectedErrorToasts: boolean;
  failOnUnexpectedErrorToasts: void;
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
        'recordPlaywrightErrorToast',
        (text: string) => {
          unexpectedErrorToasts.push(text);
        }
      );
      await page.addInitScript((selector: string) => {
        const win = window as unknown as {
          recordPlaywrightErrorToast?: (text: string) => void;
        };
        const seen = new WeakSet<Element>();
        const recordErrorToasts = (): void => {
          document.querySelectorAll(selector).forEach((element) => {
            if (seen.has(element)) {
              return;
            }
            seen.add(element);
            const text = (element.textContent ?? '')
              .replace(/\s+/g, ' ')
              .trim();
            win.recordPlaywrightErrorToast?.(text || '(empty error toast)');
          });
        };
        const observer = new MutationObserver(recordErrorToasts);
        const startObserving = (): void => {
          if (!document.documentElement) {
            return;
          }
          recordErrorToasts();
          observer.observe(document.documentElement, {
            childList: true,
            subtree: true,
          });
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
});

export const employerTest = mockedBase.extend<{
  mockEmployerContext: void;
}>({
  mockEmployerContext: [
    async ({ page }, use) => {
      const assertNoUnmockedBackendRequests = await createUnmockedBackendGuard(
        page
      );
      await mockAuthenticatedEmployerSession(page);
      await mockCompanyResponse(page);
      await mockOfficesResponse(page);
      await mockJobTypes(page);
      await mockDefaultEmptyUnreadMessagesCounts(page);
      await use();
      assertNoUnmockedBackendRequests();
    },
    { auto: true },
  ],
});

export const unauthenticatedTest = mockedBase.extend<{
  mockUnauthenticated: void;
}>({
  mockUnauthenticated: [
    async ({ page }, use) => {
      const assertNoUnmockedBackendRequests = await createUnmockedBackendGuard(
        page
      );
      await mockUnauthenticatedSession(page);
      await use();
      assertNoUnmockedBackendRequests();
    },
    { auto: true },
  ],
});

export const noOrganisationTest = mockedBase.extend<{
  mockNoOrganisation: void;
}>({
  mockNoOrganisation: [
    async ({ page }, use) => {
      const assertNoUnmockedBackendRequests = await createUnmockedBackendGuard(
        page
      );
      await mockAuthenticatedEmployerSession(page);
      await mockNoOrganisationCompanyResponse(page);
      await use();
      assertNoUnmockedBackendRequests();
    },
    { auto: true },
  ],
});

export const realBackendE2eTest = baseWithPageModels.extend<{
  acceptCookieBannerIfVisible: () => Promise<void>;
}>({
  acceptCookieBannerIfVisible: async ({ page }, use) => {
    await use(async () => {
      await acceptAllCookiesIfBannerVisible(page);
    });
  },
});

export { expect };
