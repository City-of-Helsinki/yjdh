import { type Page, expect, test as base } from '@playwright/test';

import {
  createCurrentUserProfile,
  createOidcUserinfo,
  DEFAULT_APPROVER_USER,
  DEFAULT_HANDLER_USER,
} from '../data/userAndDashboardFactories';
import {
  mockAuthenticatedHandlerSession,
  mockUnauthenticatedSession,
} from '../mocks/authApiMocks';
import { ApplicationListPageModel } from '../page-models/ApplicationListPageModel';
import { ApplicationNotesAndTimelineModel } from '../page-models/ApplicationNotesAndTimelineModel';
import { AssignmentControlsModel } from '../page-models/AssignmentControlsModel';
import { DashboardPageModel } from '../page-models/DashboardPageModel';
import { EmployerApplicationDetailPageModel } from '../page-models/EmployerApplicationDetailPageModel';
import { HeaderNavigationModel } from '../page-models/HeaderNavigationModel';
import { LoginPageModel } from '../page-models/LoginPageModel';
import { RejectEmployerApplicationDialogModel } from '../page-models/RejectEmployerApplicationDialogModel';
import { YouthApplicationDetailPageModel } from '../page-models/YouthApplicationDetailPageModel';
import { dismissCookieBannerIfVisible } from './cookieConsentHelper';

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

export const handlerTest = baseWithPageModels.extend<{
  mockHandlerAuth: void;
}>({
  mockHandlerAuth: [
    async ({ page }, use) => {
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
    },
    { auto: true },
  ],
});

export const approverTest = baseWithPageModels.extend<{
  mockApproverAuth: void;
}>({
  mockApproverAuth: [
    async ({ page }, use) => {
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
    },
    { auto: true },
  ],
});

export const unauthenticatedTest = baseWithPageModels.extend<{
  mockUnauthenticated: void;
}>({
  mockUnauthenticated: [
    async ({ page }, use) => {
      await mockUnauthenticatedSession(page);
      await use();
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
      await dismissCookieBannerIfVisible(page);
    };
    await use(authenticate);
  },
});

export { expect };
