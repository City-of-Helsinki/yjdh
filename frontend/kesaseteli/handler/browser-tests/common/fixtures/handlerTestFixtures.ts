import { type Page, expect, test as base } from '@playwright/test';

import { DEFAULT_APPROVER_USER, DEFAULT_HANDLER_USER } from '../data/users';
import {
  createCurrentUserProfile,
  createOidcUserinfo,
} from '../factories/user';
import {
  mockAuthenticatedHandlerSession,
  mockUnauthenticatedSession,
} from '../mocks/authApiMocks';
import { escapeRegExp, MOCKED_BACKEND_ORIGIN } from '../mocks/corsRouteHelper';
import { ApplicationListPageModel } from '../page-models/ApplicationListPageModel';
import { ApplicationNotesAndTimelineModel } from '../page-models/ApplicationNotesAndTimelineModel';
import { AssignmentControlsModel } from '../page-models/AssignmentControlsModel';
import { DashboardPageModel } from '../page-models/DashboardPageModel';
import { EmployerApplicationDetailPageModel } from '../page-models/EmployerApplicationDetailPageModel';
import { HeaderNavigationModel } from '../page-models/HeaderNavigationModel';
import { LoginPageModel } from '../page-models/LoginPageModel';
import { RejectEmployerApplicationDialogModel } from '../page-models/RejectEmployerApplicationDialogModel';
import { YouthApplicationDetailPageModel } from '../page-models/YouthApplicationDetailPageModel';
import { acceptAllCookiesIfBannerVisible } from './cookieConsentHelper';

export type HandlerPageModelFixtures = {
  loginPage: LoginPageModel;
  headerNavigation: HeaderNavigationModel;
  dashboardPage: DashboardPageModel;
  applicationListPage: ApplicationListPageModel;
  employerApplicationDetailPage: EmployerApplicationDetailPageModel;
  youthApplicationDetailPage: YouthApplicationDetailPageModel;
  rejectEmployerApplicationDialog: RejectEmployerApplicationDialogModel;
  assignmentControls: AssignmentControlsModel;
  notesAndTimeline: ApplicationNotesAndTimelineModel;
  failOnUncaughtPageErrors: void;
};

export type RealBackendE2eFixtures = HandlerPageModelFixtures & {
  authenticateWithMockAdfs: () => Promise<void>;
};

const attachPageModelFixtures = (page: Page) => ({
  loginPage: new LoginPageModel(page),
  headerNavigation: new HeaderNavigationModel(page),
  dashboardPage: new DashboardPageModel(page),
  applicationListPage: new ApplicationListPageModel(page),
  employerApplicationDetailPage: new EmployerApplicationDetailPageModel(page),
  youthApplicationDetailPage: new YouthApplicationDetailPageModel(page),
  rejectEmployerApplicationDialog: new RejectEmployerApplicationDialogModel(
    page
  ),
  assignmentControls: new AssignmentControlsModel(page),
  notesAndTimeline: new ApplicationNotesAndTimelineModel(page),
});

const baseWithPageModels = base.extend<HandlerPageModelFixtures>({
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
  loginPage: async ({ page }, use) => {
    await use(attachPageModelFixtures(page).loginPage);
  },
  headerNavigation: async ({ page }, use) => {
    await use(attachPageModelFixtures(page).headerNavigation);
  },
  dashboardPage: async ({ page }, use) => {
    await use(attachPageModelFixtures(page).dashboardPage);
  },
  applicationListPage: async ({ page }, use) => {
    await use(attachPageModelFixtures(page).applicationListPage);
  },
  employerApplicationDetailPage: async ({ page }, use) => {
    await use(attachPageModelFixtures(page).employerApplicationDetailPage);
  },
  youthApplicationDetailPage: async ({ page }, use) => {
    await use(attachPageModelFixtures(page).youthApplicationDetailPage);
  },
  rejectEmployerApplicationDialog: async ({ page }, use) => {
    await use(attachPageModelFixtures(page).rejectEmployerApplicationDialog);
  },
  assignmentControls: async ({ page }, use) => {
    await use(attachPageModelFixtures(page).assignmentControls);
  },
  notesAndTimeline: async ({ page }, use) => {
    await use(attachPageModelFixtures(page).notesAndTimeline);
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
  allowUnexpectedErrorToasts: boolean;
  failOnUnexpectedErrorToasts: void;
}>({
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

export const handlerTest = mockedBase.extend<{
  mockHandlerAuth: void;
}>({
  mockHandlerAuth: [
    async ({ page }, use) => {
      const assertNoUnmockedBackendRequests = await createUnmockedBackendGuard(
        page
      );
      await mockAuthenticatedHandlerSession(page, {
        userinfo: createOidcUserinfo(DEFAULT_HANDLER_USER),
        currentUser: createCurrentUserProfile({
          id: DEFAULT_HANDLER_USER.id,
          username: DEFAULT_HANDLER_USER.id,
          name: DEFAULT_HANDLER_USER.name,
          email: DEFAULT_HANDLER_USER.email,
          is_approver: false,
        }),
      });
      await use();
      assertNoUnmockedBackendRequests();
    },
    { auto: true },
  ],
});

export const approverTest = mockedBase.extend<{
  mockApproverAuth: void;
}>({
  mockApproverAuth: [
    async ({ page }, use) => {
      const assertNoUnmockedBackendRequests = await createUnmockedBackendGuard(
        page
      );
      await mockAuthenticatedHandlerSession(page, {
        userinfo: createOidcUserinfo(DEFAULT_APPROVER_USER),
        currentUser: createCurrentUserProfile({
          id: DEFAULT_APPROVER_USER.id,
          username: DEFAULT_APPROVER_USER.id,
          name: DEFAULT_APPROVER_USER.name,
          email: DEFAULT_APPROVER_USER.email,
          is_approver: true,
        }),
      });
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

export const realBackendE2eTest = baseWithPageModels.extend<{
  authenticateWithMockAdfs: () => Promise<void>;
}>({
  authenticateWithMockAdfs: async ({ page, loginPage }, use) => {
    const authenticate = async (): Promise<void> => {
      await loginPage.goto();
      await loginPage.expectLoaded();
      await loginPage.clickLoginButton();
      await page.waitForURL((url) => !url.pathname.startsWith('/login'), {
        timeout: 30_000,
      });
      await acceptAllCookiesIfBannerVisible(page);
    };
    await use(authenticate);
  },
});

export { expect };
