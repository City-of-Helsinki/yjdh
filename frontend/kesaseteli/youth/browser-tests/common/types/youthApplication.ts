import type AdditionalInfoReasonType from 'kesaseteli-shared/types/additional-info-reason-type';

export type YouthApplicationFormInput = {
  first_name: string;
  last_name: string;
  social_security_number: string;
  postcode: string;
  school: string;
  is_unlisted_school: boolean;
  phone_number: string;
  email: string;
  /**
   * 0-based index of the target group radio button to select.
   * Defaults to 1 for 17-year-olds (upper secondary) and 0 otherwise (9th grader).
   */
  targetGroupIndex?: number;
};

export type AdditionalInfoFormInput = {
  additional_info_user_reasons: AdditionalInfoReasonType[];
  additional_info_description: string;
};
