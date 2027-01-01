import type { Language } from 'shared/i18n/i18n';

import type { LocalizedTargetGroup } from '../types/summerVoucherConfiguration';

export const TARGET_GROUPS_BY_LANGUAGE: Record<
  Language,
  LocalizedTargetGroup[]
> = {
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

export const DEFAULT_SUMMER_VOUCHER_CONFIGURATION_VALUES = {
  voucher_value_in_euros: 350,
  min_work_compensation_in_euros: 400,
  min_work_hours: 60,
} as const;
