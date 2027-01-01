import type { Page } from '@playwright/test';
import type Company from 'kesaseteli-shared/types/company';

import { DEFAULT_COMPANY, DEFAULT_OFFICES } from '../data/company';
import { DEFAULT_EMPLOYER_USER } from '../data/user';
import { createCompany } from '../factories/company';
import { createOidcUserinfo } from '../factories/user';
import type { MockOidcUserinfo } from '../types/user';
import {
  buildBackendUrlPattern,
  registerBackendJsonRoute,
} from './corsRouteHelper';

export const mockAuthenticatedEmployerSession = async (
  page: Page,
  {
    userinfo = createOidcUserinfo(DEFAULT_EMPLOYER_USER),
  }: {
    userinfo?: MockOidcUserinfo;
  } = {}
): Promise<void> => {
  await registerBackendJsonRoute(page, {
    pathPattern: buildBackendUrlPattern('/oidc/userinfo/'),
    method: 'GET',
    body: userinfo,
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

export const mockCompanyResponse = async (
  page: Page,
  company: Partial<Company> = createCompany(DEFAULT_COMPANY),
  { status = 200 }: { status?: number } = {}
): Promise<void> => {
  await registerBackendJsonRoute(page, {
    pathPattern: buildBackendUrlPattern('/v1/company/'),
    method: 'GET',
    status,
    body: company,
  });
};

export const mockNoOrganisationCompanyResponse = async (
  page: Page,
  {
    status = 403,
    body = { detail: 'No organisation authorization.' },
  }: {
    status?: number;
    body?: unknown;
  } = {}
): Promise<void> => {
  await registerBackendJsonRoute(page, {
    pathPattern: buildBackendUrlPattern('/v1/company/'),
    method: 'GET',
    status,
    body,
  });
};

export const mockOfficesResponse = async (
  page: Page,
  offices: Array<string | { name: string }> = DEFAULT_OFFICES,
  {
    onRequest,
  }: {
    onRequest?: (url: string) => void;
  } = {}
): Promise<void> => {
  const escapedPath = '/v1/company/[^/]+/offices/';
  await registerBackendJsonRoute(page, {
    pathPattern: new RegExp(
      `^${(
        process.env.NEXT_PUBLIC_BACKEND_URL ?? 'http://localhost:8000'
      ).replace(/[$()*+.?[\\\]^{|}]/g, '\\$&')}${escapedPath}(?:\\?.*)?$`
    ),
    method: 'GET',
    body: offices,
    onRequest: (request) => onRequest?.(request.url()),
  });
};
