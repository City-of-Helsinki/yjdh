import type { Page } from '@playwright/test';

import type { DashboardStatsResponse } from '../../../src/hooks/backend/useDashboardStatsQuery';
import { DEFAULT_HANDLER_USER } from '../data/users';
import {
  createCurrentUserProfile,
  createOidcUserinfo,
} from '../factories/user';
import type { MockCurrentUserProfile, MockOidcUserinfo } from '../types/user';
import {
  buildBackendUrlPattern,
  registerBackendJsonRoute,
} from './corsRouteHelper';

export const mockAuthenticatedHandlerSession = async (
  page: Page,
  {
    userinfo = createOidcUserinfo(DEFAULT_HANDLER_USER),
    currentUser = createCurrentUserProfile({
      id: userinfo.id,
      username: userinfo.id,
      name: userinfo.name,
      email: userinfo.email,
      is_approver: false,
    }),
  }: {
    userinfo?: MockOidcUserinfo;
    currentUser?: MockCurrentUserProfile;
  } = {}
): Promise<void> => {
  await registerBackendJsonRoute(page, {
    pathPattern: buildBackendUrlPattern('/oidc/userinfo/'),
    method: 'GET',
    body: userinfo,
  });

  await registerBackendJsonRoute(page, {
    pathPattern: buildBackendUrlPattern('/v1/users/me/'),
    method: 'GET',
    body: currentUser,
  });
};

export const mockUnauthenticatedSession = async (page: Page): Promise<void> => {
  await registerBackendJsonRoute(page, {
    pathPattern: buildBackendUrlPattern('/oidc/userinfo/'),
    method: 'GET',
    status: 401,
    body: { detail: 'Authentication credentials were not provided.' },
  });
};

export const mockCurrentUserRoleLookupFailure = async (
  page: Page,
  onRequest?: () => void
): Promise<void> => {
  await registerBackendJsonRoute(page, {
    pathPattern: buildBackendUrlPattern('/v1/users/me/'),
    method: 'GET',
    status: 500,
    body: { detail: 'Internal server error' },
    onRequest: () => onRequest?.(),
  });
};

export const mockDashboardStatsResponse = async (
  page: Page,
  stats: DashboardStatsResponse
): Promise<void> => {
  await registerBackendJsonRoute(page, {
    pathPattern: buildBackendUrlPattern('/v1/dashboard/stats/'),
    method: 'GET',
    body: stats,
  });
};
