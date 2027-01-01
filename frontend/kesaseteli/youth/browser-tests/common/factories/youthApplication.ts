import { YouthApplicationStatus } from 'kesaseteli-shared/constants/youth-application-status';
import type CreatedYouthApplication from 'kesaseteli-shared/types/created-youth-application';

import { DEFAULT_SCHOOLS } from '../data/schools';
import { VTJ_MOCK_PROFILES } from '../data/vtjProfiles';
import type {
  AdditionalInfoFormInput,
  YouthApplicationFormInput,
} from '../types/youthApplication';
import { create9thGraderSsn, createSsnForAge } from './ssn';

let uniqueCounter = 0;
const nextUniqueToken = (): string => {
  uniqueCounter += 1;
  return `${Date.now().toString(36)}-${uniqueCounter}-${Math.random()
    .toString(36)
    .slice(2, 6)}`;
};

export const createYouthApplicationFormInput = (
  overrides: Partial<YouthApplicationFormInput> = {}
): YouthApplicationFormInput => {
  const token = nextUniqueToken();
  const ssn = overrides.social_security_number ?? create9thGraderSsn();
  const isUnlistedSchool = overrides.is_unlisted_school ?? false;

  return {
    ...VTJ_MOCK_PROFILES.livesInHelsinki,
    social_security_number: ssn,
    postcode: '00100',
    school: isUnlistedSchool ? 'Muu testikoulu' : DEFAULT_SCHOOLS[0],
    is_unlisted_school: isUnlistedSchool,
    phone_number: '0401234567',
    email: `youth-${token}@example.com`,
    ...overrides,
  };
};

export const createAutoAcceptedApplicationInput = (
  overrides: Partial<YouthApplicationFormInput> = {}
): YouthApplicationFormInput =>
  createYouthApplicationFormInput({
    ...VTJ_MOCK_PROFILES.livesInHelsinki,
    social_security_number: create9thGraderSsn(),
    ...overrides,
  });

export const createAdditionalInfoApplicationInput = (
  overrides: Partial<YouthApplicationFormInput> = {}
): YouthApplicationFormInput =>
  createYouthApplicationFormInput({
    ...VTJ_MOCK_PROFILES.livesInHelsinki,
    social_security_number: createSsnForAge(99),
    ...overrides,
  });

export const createAdditionalInfoInput = (
  overrides: Partial<AdditionalInfoFormInput> = {}
): AdditionalInfoFormInput => ({
  additional_info_user_reasons: ['other'],
  additional_info_description: 'Lisätietoperustelu hakemukselle.',
  ...overrides,
});

export const createCreatedYouthApplication = (
  overrides: Partial<CreatedYouthApplication> = {}
): CreatedYouthApplication => {
  const input = createAutoAcceptedApplicationInput();
  return {
    id: `youth-app-${nextUniqueToken()}`,
    first_name: input.first_name,
    last_name: input.last_name,
    social_security_number: input.social_security_number,
    school: input.school,
    is_unlisted_school: input.is_unlisted_school,
    email: input.email,
    phone_number: input.phone_number,
    postcode: input.postcode,
    language: 'fi',
    target_group: '9th_grader',
    status: YouthApplicationStatus.SUBMITTED,
    ...overrides,
  };
};
