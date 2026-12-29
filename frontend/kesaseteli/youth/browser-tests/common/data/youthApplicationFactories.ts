import { FinnishSSN } from 'finnish-ssn';
import { YouthApplicationStatus } from 'kesaseteli-shared/constants/youth-application-status';
import type AdditionalInfoReasonType from 'kesaseteli-shared/types/additional-info-reason-type';
import type CreatedYouthApplication from 'kesaseteli-shared/types/created-youth-application';
import type SummerVoucherConfiguration from 'kesaseteli-shared/types/summer-voucher-configuration';
import type { Language } from 'shared/i18n/i18n';

export const DEFAULT_SCHOOLS: readonly string[] = [
  'Aleksis Kiven peruskoulu',
  'Haagan peruskoulu',
  'Helsingin normaalilyseo',
  'Helsingin yhteislyseo',
  'Hiidenkiven peruskoulu',
  'Kannelmäen peruskoulu',
  'Käpylän peruskoulu',
  'Malmin peruskoulu',
  'Myllypuron peruskoulu',
  'Pohjois-Haagan yhteiskoulu',
  'Töölön yhteiskoulu',
];

export type LocalizedTargetGroup = {
  id: string;
  name: string;
  description: string;
};

const TARGET_GROUPS_BY_LANGUAGE: Record<Language, LocalizedTargetGroup[]> = {
  fi: [
    {
      id: '9th_grader',
      name: '9.-luokkalaiset',
      description: 'Peruskoulun 9.-luokkalaiset',
    },
    {
      id: 'upper_secondary_1st_year',
      name: 'Toisen asteen 1. vuoden opiskelijat',
      description: 'Lukion ja ammatillisen koulutuksen 1. vuoden opiskelijat',
    },
  ],
  sv: [
    {
      id: '9th_grader',
      name: 'Elever i årskurs 9',
      description: 'Grundskolans elever i årskurs 9',
    },
    {
      id: 'upper_secondary_1st_year',
      name: 'Första årets studerande på andra stadiet',
      description: 'Gymnasiet och yrkesutbildning',
    },
  ],
  en: [
    {
      id: '9th_grader',
      name: '9th graders',
      description: 'Comprehensive school 9th graders',
    },
    {
      id: 'upper_secondary_1st_year',
      name: '1st year upper secondary students',
      description: 'General and vocational upper secondary students',
    },
  ],
};

export const createSummerVoucherConfiguration = ({
  lang = 'fi',
  ...overrides
}: Partial<SummerVoucherConfiguration> & {
  lang?: Language;
} = {}): SummerVoucherConfiguration => ({
  year: new Date().getFullYear(),
  voucher_value_in_euros: 350,
  min_work_compensation_in_euros: 400,
  min_work_hours: 60,
  target_groups: TARGET_GROUPS_BY_LANGUAGE[lang],
  ...overrides,
});

/**
 * First/last name combinations recognized by Django's mock VTJ service when
 * `NEXT_PUBLIC_MOCK_FLAG=True` (and mirrored by our mocked Playwright API).
 */
export const VTJ_MOCK_PROFILES = {
  livesInHelsinki: {
    first_name: 'VTJ-testi',
    last_name: 'Kotikunta Helsinki',
  },
  livesOutsideHelsinki: {
    first_name: 'VTJ-testi',
    last_name: 'Kotikunta Utsjoki',
  },
  isDead: {
    first_name: 'VTJ-testi',
    last_name: 'Kuollut',
  },
  vtjNotFound: {
    first_name: 'VTJ-testi',
    last_name: 'Ei löydy',
  },
  vtjTimeout: {
    first_name: 'VTJ-testi',
    last_name: 'Ei vastaa',
  },
  vtjDifferentLastName: {
    first_name: 'VTJ-testi',
    last_name: 'Väärä sukunimi',
  },
} as const;

let uniqueCounter = 0;
const nextUniqueToken = (): string => {
  uniqueCounter += 1;
  return `${Date.now().toString(36)}-${uniqueCounter}-${Math.random()
    .toString(36)
    .slice(2, 6)}`;
};

/**
 * Generates a valid Finnish SSN whose birth year equals `birthYear`.
 */
export const createFinnishSsnForBirthYear = (birthYear: number): string => {
  const ageThisYear = new Date().getFullYear() - birthYear;
  for (let attempt = 0; attempt < 200; attempt += 1) {
    const candidateAge =
      attempt % 2 === 0 ? ageThisYear : Math.max(0, ageThisYear - 1);
    const ssn = FinnishSSN.createWithAge(candidateAge);
    const parsed = FinnishSSN.parse(ssn);
    if (parsed.dateOfBirth.getFullYear() === birthYear) {
      return ssn;
    }
  }
  throw new Error(`Could not generate Finnish SSN for birth year ${birthYear}`);
};

export const createSsnForAge = (ageThisYear: number): string =>
  createFinnishSsnForBirthYear(new Date().getFullYear() - ageThisYear);

export const create9thGraderSsn = (): string => createSsnForAge(16);

export const createUpperSecondary1stYearSsn = (): string => createSsnForAge(17);

export const getAgeThisYearFromSsn = (ssn?: string): number => {
  if (!ssn || ssn.length < 7) {
    return 16;
  }
  let year = Number.parseInt(ssn.slice(4, 6), 10);
  const separator = ssn.charAt(6).toUpperCase();
  if (separator === '+') {
    year += 1800;
  } else if (['A', 'B', 'C', 'D', 'E', 'F'].includes(separator)) {
    year += 2000;
  } else {
    year += 1900;
  }
  return new Date().getFullYear() - year;
};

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

export type AdditionalInfoFormInput = {
  additional_info_user_reasons: AdditionalInfoReasonType[];
  additional_info_description: string;
};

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
