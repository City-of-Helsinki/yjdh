import type { Page, Request, Route } from '@playwright/test';
import { YouthApplicationStatus } from 'kesaseteli-shared/constants/youth-application-status';
import type AdditionalInfoReasonType from 'kesaseteli-shared/types/additional-info-reason-type';
import type CreatedYouthApplication from 'kesaseteli-shared/types/created-youth-application';
import type SummerVoucherConfiguration from 'kesaseteli-shared/types/summer-voucher-configuration';
import type { Language } from 'shared/i18n/i18n';

import { DEFAULT_SCHOOLS } from '../data/schools';
import { VTJ_MOCK_PROFILES } from '../data/vtjProfiles';
import { getAgeThisYearFromSsn } from '../factories/ssn';
import { createSummerVoucherConfiguration } from '../factories/summerVoucherConfiguration';
import {
  buildBackendUrlPattern,
  escapeRegExp,
  fulfillBackendRedirect,
  fulfillCorsJsonResponse,
  fulfillCorsPreflight,
  MOCKED_BACKEND_ORIGIN,
  parseJsonRequestBody,
  registerBackendJsonRoute,
} from './corsRouteHelper';

const SUPPORTED_LANGUAGES: readonly Language[] = ['fi', 'sv', 'en'];

const parseAcceptLanguage = (request: Request): Language => {
  const header = (request.headers()['accept-language'] ?? 'fi').toLowerCase();
  const matched = SUPPORTED_LANGUAGES.find((lang) => header.startsWith(lang));
  return matched ?? 'fi';
};

export const mockSummerVoucherConfiguration = async (
  page: Page,
  configsOrResolver:
    | SummerVoucherConfiguration[]
    | ((lang: Language, request: Request) => SummerVoucherConfiguration[]) = (
    lang
  ) => [createSummerVoucherConfiguration({ lang })]
): Promise<void> => {
  await page.route(
    buildBackendUrlPattern('/v1/summer_voucher_configuration/'),
    async (route) => {
      const request = route.request();
      if (request.method() === 'OPTIONS') {
        await fulfillCorsPreflight(route);
        return;
      }
      if (request.method().toUpperCase() !== 'GET') {
        await route.fallback();
        return;
      }
      const lang = parseAcceptLanguage(request);
      const body =
        typeof configsOrResolver === 'function'
          ? configsOrResolver(lang, request)
          : configsOrResolver;
      await fulfillCorsJsonResponse(route, { status: 200, body });
    }
  );
};

export const mockSchoolsList = async (
  page: Page,
  schools: readonly string[] = DEFAULT_SCHOOLS
): Promise<void> => {
  await registerBackendJsonRoute(page, {
    pathPattern: buildBackendUrlPattern('/v1/schools/'),
    method: 'GET',
    status: 200,
    body: [...schools],
  });
};

export type SubmittedYouthApplicationPayload = {
  first_name: string;
  last_name: string;
  social_security_number: string;
  postcode: string;
  school: string;
  is_unlisted_school: boolean;
  phone_number: string;
  email: string;
  target_group?: string;
  language?: Language;
  request_additional_information?: boolean;
};

export type SubmittedAdditionalInfoPayload = {
  additional_info_user_reasons: AdditionalInfoReasonType[];
  additional_info_description: string;
  language?: Language;
};

export const mockCreateYouthApplication = async (
  page: Page,
  handler:
    | {
        status?: number;
        body?: unknown;
        onRequest?: (payload: SubmittedYouthApplicationPayload) => void;
      }
    | ((
        payload: SubmittedYouthApplicationPayload,
        request: Request
      ) => { status?: number; body?: unknown })
): Promise<void> => {
  await page.route(
    buildBackendUrlPattern('/v1/youthapplications/'),
    async (route) => {
      const request = route.request();
      if (request.method() === 'OPTIONS') {
        await fulfillCorsPreflight(route);
        return;
      }
      if (request.method().toUpperCase() !== 'POST') {
        await route.fallback();
        return;
      }
      const payload =
        parseJsonRequestBody<SubmittedYouthApplicationPayload>(request);
      if (typeof handler === 'function') {
        const result = handler(payload, request);
        await fulfillCorsJsonResponse(route, result);
        return;
      }
      handler.onRequest?.(payload);
      await fulfillCorsJsonResponse(route, {
        status: handler.status ?? 200,
        body: handler.body,
      });
    }
  );
};

export const mockYouthApplicationActivation = async (
  page: Page,
  handler: (applicationId: string, route: Route) => Promise<string> | string
): Promise<void> => {
  const escapedOrigin = escapeRegExp(MOCKED_BACKEND_ORIGIN);
  const pattern = new RegExp(
    `^${escapedOrigin}/v1/youthapplications/([^/]+)/activate/?(?:\\?.*)?$`
  );
  await page.route(pattern, async (route) => {
    const match = route.request().url().match(pattern);
    const applicationId = match?.[1] ?? '';
    const redirectPath = await handler(applicationId, route);
    await fulfillBackendRedirect(route, redirectPath);
  });
};

export const mockYouthApplicationStatus = async (
  page: Page,
  applicationId: string,
  response:
    | YouthApplicationStatus
    | {
        statusCode?: number;
        body?: unknown;
      }
): Promise<void> => {
  const pathPattern = buildBackendUrlPattern(
    `/v1/youthapplications/${applicationId}/status/`
  );
  if (typeof response === 'string') {
    await registerBackendJsonRoute(page, {
      pathPattern,
      method: 'GET',
      status: 200,
      body: { status: response },
    });
    return;
  }
  await registerBackendJsonRoute(page, {
    pathPattern,
    method: 'GET',
    status: response.statusCode ?? 200,
    body: response.body ?? {},
  });
};

export const mockCreateAdditionalInfo = async (
  page: Page,
  applicationId: string,
  {
    status = 200,
    body = { id: applicationId },
    onRequest,
  }: {
    status?: number;
    body?: unknown;
    onRequest?: (payload: SubmittedAdditionalInfoPayload) => void;
  } = {}
): Promise<void> => {
  await registerBackendJsonRoute(page, {
    pathPattern: buildBackendUrlPattern(
      `/v1/youthapplications/${applicationId}/additional_info/`
    ),
    method: 'POST',
    status,
    body,
    onRequest: (request) => {
      onRequest?.(
        parseJsonRequestBody<SubmittedAdditionalInfoPayload>(request)
      );
    },
  });
};

export type StoredMockYouthApplication = {
  id: string;
  payload: SubmittedYouthApplicationPayload;
  status: YouthApplicationStatus;
  expired: boolean;
  additionalInfo?: SubmittedAdditionalInfoPayload;
};

export type StatefulYouthApiController = {
  getApplications: () => StoredMockYouthApplication[];
  getApplication: (id: string) => StoredMockYouthApplication | undefined;
  markExpired: (id: string) => void;
  markRejected: (id: string) => void;
};

const withLocalePrefix = (lang: Language | undefined, path: string): string => {
  const normalizedPath = path.startsWith('/') ? path : `/${path}`;
  if (!lang || lang === 'fi') {
    return normalizedPath;
  }
  return `/${lang}${normalizedPath}`;
};

const isTargetGroupAge = (ssn: string): boolean => {
  const age = getAgeThisYearFromSsn(ssn);
  return age >= 15 && age <= 18;
};

const needsAdditionalInfo = (
  payload: SubmittedYouthApplicationPayload
): boolean => {
  if (payload.request_additional_information) {
    return true;
  }
  if (payload.last_name === VTJ_MOCK_PROFILES.livesOutsideHelsinki.last_name) {
    return true;
  }
  if (!isTargetGroupAge(payload.social_security_number)) {
    return true;
  }
  return false;
};

const isBlockingActiveStatus = (status: YouthApplicationStatus): boolean =>
  status !== YouthApplicationStatus.REJECTED;

/**
 * Lightweight stateful in-memory mock controller simulating the Youth
 * Application backend lifecycle (submission, VTJ outcomes, duplicate checks,
 * activation 302 redirects, controllable expiration, additional info, and
 * simulated handler rejection) so multi-step flows run fast and deterministically
 * without leaving Youth UI.
 */
export const createStatefulYouthApplicationApiMock = async (
  page: Page
): Promise<StatefulYouthApiController> => {
  const applications = new Map<string, StoredMockYouthApplication>();
  let sequence = 0;

  await mockCreateYouthApplication(page, (payload) => {
    // Simulated VTJ timeout -> 500
    if (
      payload.first_name === VTJ_MOCK_PROFILES.vtjTimeout.first_name &&
      payload.last_name === VTJ_MOCK_PROFILES.vtjTimeout.last_name
    ) {
      return { status: 500, body: { detail: 'VTJ timeout' } };
    }

    // Simulated VTJ dead / not found -> 400 inadmissible_data
    if (
      payload.first_name === VTJ_MOCK_PROFILES.isDead.first_name &&
      (payload.last_name === VTJ_MOCK_PROFILES.isDead.last_name ||
        payload.last_name === VTJ_MOCK_PROFILES.vtjNotFound.last_name)
    ) {
      return { status: 400, body: { code: 'inadmissible_data' } };
    }

    // Simulated VTJ last name mismatch -> 400 please_recheck_data unless force-submitted
    if (
      payload.first_name ===
        VTJ_MOCK_PROFILES.vtjDifferentLastName.first_name &&
      payload.last_name === VTJ_MOCK_PROFILES.vtjDifferentLastName.last_name &&
      !payload.request_additional_information
    ) {
      return { status: 400, body: { code: 'please_recheck_data' } };
    }

    const existingApps = [...applications.values()];

    // Duplicate email (non-expired, non-rejected) -> inadmissible_data
    const hasBlockingEmail = existingApps.some(
      (app) =>
        !app.expired &&
        isBlockingActiveStatus(app.status) &&
        app.payload.email.toLowerCase() === payload.email.toLowerCase()
    );
    if (hasBlockingEmail) {
      return { status: 400, body: { code: 'inadmissible_data' } };
    }

    // Duplicate SSN on an already-activated, non-rejected app -> inadmissible_data
    const hasActivatedSsn = existingApps.some(
      (app) =>
        app.status !== YouthApplicationStatus.SUBMITTED &&
        isBlockingActiveStatus(app.status) &&
        app.payload.social_security_number === payload.social_security_number
    );
    if (hasActivatedSsn) {
      return { status: 400, body: { code: 'inadmissible_data' } };
    }

    sequence += 1;
    const id = `mock-youth-app-${sequence}`;
    const stored: StoredMockYouthApplication = {
      id,
      payload,
      status: YouthApplicationStatus.SUBMITTED,
      expired: false,
    };
    applications.set(id, stored);

    const responseBody: CreatedYouthApplication = {
      id,
      first_name: payload.first_name,
      last_name: payload.last_name,
      social_security_number: payload.social_security_number,
      school: payload.school,
      is_unlisted_school: payload.is_unlisted_school,
      email: payload.email,
      phone_number: payload.phone_number,
      postcode: payload.postcode,
      language: payload.language ?? 'fi',
      target_group: payload.target_group ?? '9th_grader',
      status: YouthApplicationStatus.SUBMITTED,
    };
    return { status: 201, body: responseBody };
  });

  await mockYouthApplicationActivation(page, (applicationId) => {
    const app = applications.get(applicationId);
    if (!app) {
      return '/expired';
    }

    const lang = app.payload.language ?? 'fi';

    const samePersonActiveNonRejected = [...applications.values()].some(
      (other) =>
        other.payload.social_security_number ===
          app.payload.social_security_number &&
        other.status !== YouthApplicationStatus.SUBMITTED &&
        other.status !== YouthApplicationStatus.REJECTED
    );

    if (samePersonActiveNonRejected) {
      if (
        app.status === YouthApplicationStatus.ADDITIONAL_INFORMATION_REQUESTED
      ) {
        return withLocalePrefix(lang, `/additional_info?id=${app.id}`);
      }
      return withLocalePrefix(lang, '/already_activated');
    }

    if (app.expired) {
      return withLocalePrefix(lang, '/expired');
    }

    if (needsAdditionalInfo(app.payload)) {
      app.status = YouthApplicationStatus.ADDITIONAL_INFORMATION_REQUESTED;
      return withLocalePrefix(lang, `/additional_info?id=${app.id}`);
    }

    app.status = YouthApplicationStatus.ACCEPTED;
    return withLocalePrefix(lang, '/accepted');
  });

  const escapedOrigin = escapeRegExp(MOCKED_BACKEND_ORIGIN);
  const statusPattern = new RegExp(
    `^${escapedOrigin}/v1/youthapplications/([^/]+)/status/?(?:\\?.*)?$`
  );
  await page.route(statusPattern, async (route) => {
    const request = route.request();
    if (request.method() === 'OPTIONS') {
      await fulfillCorsPreflight(route);
      return;
    }
    const match = request.url().match(statusPattern);
    const applicationId = match?.[1] ?? '';
    const app = applications.get(applicationId);
    if (!app) {
      await fulfillCorsJsonResponse(route, {
        status: 404,
        body: { detail: 'Not found.' },
      });
      return;
    }
    await fulfillCorsJsonResponse(route, {
      status: 200,
      body: { status: app.status },
    });
  });

  const additionalInfoPattern = new RegExp(
    `^${escapedOrigin}/v1/youthapplications/([^/]+)/additional_info/?(?:\\?.*)?$`
  );
  await page.route(additionalInfoPattern, async (route) => {
    const request = route.request();
    if (request.method() === 'OPTIONS') {
      await fulfillCorsPreflight(route);
      return;
    }
    const match = request.url().match(additionalInfoPattern);
    const applicationId = match?.[1] ?? '';
    const app = applications.get(applicationId);
    if (
      !app ||
      app.status !== YouthApplicationStatus.ADDITIONAL_INFORMATION_REQUESTED
    ) {
      await fulfillCorsJsonResponse(route, {
        status: 400,
        body: { detail: 'Invalid status for setting additional info' },
      });
      return;
    }
    const payload =
      parseJsonRequestBody<SubmittedAdditionalInfoPayload>(request);
    app.additionalInfo = payload;
    app.status = YouthApplicationStatus.ADDITIONAL_INFORMATION_PROVIDED;
    await fulfillCorsJsonResponse(route, {
      status: 201,
      body: { id: app.id, ...payload },
    });
  });

  return {
    getApplications: () => [...applications.values()],
    getApplication: (id: string) => applications.get(id),
    markExpired: (id: string) => {
      const app = applications.get(id);
      if (app) {
        app.expired = true;
      }
    },
    markRejected: (id: string) => {
      const app = applications.get(id);
      if (app) {
        app.status = YouthApplicationStatus.REJECTED;
      }
    },
  };
};
