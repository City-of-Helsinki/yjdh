import isRealIntegrationsEnabled from '../flags/is-real-integrations-enabled';
import isSuomiFiEnabled from '../flags/is-suomi-fi-enabled';

// Django contrib admin site uses this field name for redirects
export const REDIRECT_FIELD_NAME = 'next';

const suomiFiEndpoint = {
  LOGIN: '/saml2/login/',
  LOGOUT: '/saml2/logout/',
};

const helsinkiProfileEndpoint = {
  LOGIN: '/oidc/authenticate/',
  LOGOUT: '/oidc/logout/',
};

export const BackendEndpoint = {
  ADFS_LOGIN: '/oauth2/login/',
  ADFS_LOGOUT: '/oauth2/logout/',
  ADDITIONAL_INFO: '/v1/additional_info/',
  COMPANY: '/v1/company/',
  DASHBOARD_STATS: '/v1/dashboard/stats/',
  EMPLOYER_APPLICATIONS: '/v1/employerapplications/',
  EMPLOYER_EXCEL_DOWNLOAD: '/excel-download/employer-applications/',
  EMPLOYER_SUMMER_VOUCHERS: '/v1/employersummervouchers/',
  HANDLER_NOTES: '/v1/handlernotes/',
  ATTACHMENTS: '/attachments/',
  USER: '/oidc/userinfo/',
  CURRENT_USER: '/v1/users/me/',
  YOUTH_APPLICATIONS: '/v1/youthapplications/',
  CREATE_YOUTH_APPLICATION_WITHOUT_SSN:
    '/v1/youthapplications/create-without-ssn/',
  EMPLOYMENT: '/v1/youthapplications/fetch_employee_data/',
  SCHOOLS: '/v1/schools/',
  SUMMER_VOUCHER_CONFIGURATION: '/v1/summer_voucher_configuration/',
  JOB_TYPES: '/v1/job_types/',
  TEMPLATES: '/v1/templates/',
  ...(isRealIntegrationsEnabled() && isSuomiFiEnabled()
    ? suomiFiEndpoint
    : helsinkiProfileEndpoint),
} as const;

export const BackendEndPoints = Object.values(BackendEndpoint);

export type BackendPath =
  (typeof BackendEndpoint)[keyof typeof BackendEndpoint];

export const getBackendDomain = (): string =>
  process.env.NEXT_PUBLIC_BACKEND_URL || 'https://localhost:8000';

export const getBackendUrl = (path: BackendPath): string =>
  `${getBackendDomain()}${path}`;

export const getYouthApplicationQueryKey = (id: string): string =>
  `${BackendEndpoint.YOUTH_APPLICATIONS}${id}/`;

export const getYouthApplicationStatusQueryKey = (id: string): string =>
  `${getYouthApplicationQueryKey(id)}status/`;

export const getAdditionalInfoQueryKey = (id: string): string =>
  `${getYouthApplicationQueryKey(id)}additional_info/`;

export const getAdditionalInfoVerificationRequestKey = (id: string): string =>
  `${getYouthApplicationQueryKey(id)}request-verification/`;

export const getAdditionalInfoVerificationKey = (id: string): string =>
  `${getYouthApplicationQueryKey(id)}verify/`;

export const getLogoutRedirectUrl = (locale?: string): string =>
  new URL(locale ?? '', window.location.origin).toString();

// Handler notes timeline helpers
export const getEmployerApplicationQueryKey = (id: string): string =>
  `${BackendEndpoint.EMPLOYER_APPLICATIONS}${id}/`;

export const getYouthApplicationTimelineKey = (id: string): string =>
  `${BackendEndpoint.YOUTH_APPLICATIONS}${id}/timeline/`;

export const getEmployerApplicationTimelineKey = (id: string): string =>
  `${BackendEndpoint.EMPLOYER_APPLICATIONS}${id}/timeline/`;

export const getHandlerNotesQueryKey = (
  targetType: string,
  targetId: string
): string =>
  `${BackendEndpoint.HANDLER_NOTES}?target_type=${targetType}&target_id=${targetId}`;

export const getTemplatesQueryKey = (
  targetGroup: string,
  lang?: string
): string => {
  const params = new URLSearchParams();
  if (lang) {
    params.append('lang', lang);
  }
  if (targetGroup) {
    params.append('target_group', targetGroup);
  }
  const queryString = params.toString();
  return queryString
    ? `${BackendEndpoint.TEMPLATES}?${queryString}`
    : BackendEndpoint.TEMPLATES;
};
