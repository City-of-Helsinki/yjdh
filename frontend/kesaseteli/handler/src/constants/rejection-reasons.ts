/**
 * Structured rejection reasons for employer applications.
 * Mirrors backend `EmployerApplicationRejectionReason` (in
 * `backend/kesaseteli/applications/enums.py`) used by the
 * `EmployerApplication.rejection_reason` model field and reject API endpoints.
 */
export enum EmployerApplicationRejectionReason {
  EMPLOYMENT_CRITERIA_NOT_MET = 'employment_criteria_not_met',
  REQUESTED_INFO_NOT_PROVIDED_IN_TIME = 'requested_info_not_provided_in_time',
  TAX_DEBT = 'tax_debt',
  RESTRICTED_COUNTRY_CONNECTION = 'restricted_country_connection',
  PAYMENT_ERROR = 'payment_error',
  OTHER = 'other',
}

export const EMPLOYER_APPLICATION_REJECTION_REASONS: readonly EmployerApplicationRejectionReason[] =
  [
    EmployerApplicationRejectionReason.EMPLOYMENT_CRITERIA_NOT_MET,
    EmployerApplicationRejectionReason.REQUESTED_INFO_NOT_PROVIDED_IN_TIME,
    EmployerApplicationRejectionReason.TAX_DEBT,
    EmployerApplicationRejectionReason.RESTRICTED_COUNTRY_CONNECTION,
    EmployerApplicationRejectionReason.PAYMENT_ERROR,
    EmployerApplicationRejectionReason.OTHER,
  ];
