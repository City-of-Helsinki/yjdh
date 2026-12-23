import type ActivatedYouthApplication from '@frontend/kesaseteli-shared/src/types/activated-youth-application';
import type SummerVoucherConfiguration from '@frontend/kesaseteli-shared/src/types/summer-voucher-configuration';

import type { YouthApplication } from '../../../src/types/application';

const CURRENT_YEAR = new Date().getFullYear();

export const createSummerVoucherConfigurationResponse = (
  year: number = CURRENT_YEAR
): SummerVoucherConfiguration[] => [
  {
    year,
    voucher_value_in_euros: 350,
    min_work_compensation_in_euros: 500,
    min_work_hours: 60,
    target_groups: [
      {
        id: '9th_grader',
        name: '9.-luokkalaiset',
        description: '9. luokalla olevat oppilaat',
      },
    ],
  },
];

export const createYouthApplicationListItem = (
  overrides: Partial<YouthApplication> = {}
): YouthApplication => ({
  id: 'youth-app-1',
  status: 'application_handling' as YouthApplication['status'],
  first_name: 'Matti',
  last_name: 'Meikäläinen',
  social_security_number: '150510A9012',
  summer_voucher_serial_number: 'KS-2026-Y001',
  age: 16,
  birth_year: CURRENT_YEAR - 16,
  target_group_name: '9.-luokkalaiset',
  created_at: `${CURRENT_YEAR}-05-12T08:30:00Z`,
  modified_at: `${CURRENT_YEAR}-05-12T09:00:00Z`,
  assignee: null,
  ...overrides,
});

export const createYouthApplication = (
  overrides: Partial<ActivatedYouthApplication> = {}
): ActivatedYouthApplication => {
  const firstName = overrides.first_name ?? 'Matti';
  const lastName = overrides.last_name ?? 'Meikäläinen';
  const ssn = overrides.social_security_number ?? '150510A9012';
  const postcode = overrides.postcode ?? '00100';

  return {
    id: 'youth-app-1',
    status: 'application_handling' as ActivatedYouthApplication['status'],
    first_name: firstName,
    last_name: lastName,
    social_security_number: ssn,
    summer_voucher_serial_number: 'KS-2026-Y001',
    postcode,
    school: 'Helsingin lukio',
    is_unlisted_school: false,
    phone_number: '0401112233',
    email: 'matti.meikalainen@example.fi',
    target_group: '9th_grader',
    language: 'fi',
    is_vtj_data_restricted: false,
    created_at: `${CURRENT_YEAR}-05-12T08:30:00Z`,
    receipt_confirmed_at: `${CURRENT_YEAR}-05-12T08:35:00Z`,
    modified_at: `${CURRENT_YEAR}-05-12T09:00:00Z`,
    assignee: null,
    attachments: [],
    encrypted_handler_vtj_json: {
      Asiakasinfo: {
        InfoS: `${CURRENT_YEAR}-05-12`,
      },
      Henkilo: {
        Henkilotunnus: {
          '@voimassaolokoodi': '1',
          '#text': ssn,
        },
        NykyisetEtunimet: {
          Etunimet: firstName,
        },
        NykyinenSukunimi: {
          Sukunimi: lastName,
        },
        Kuolintiedot: {
          Kuollut: '0',
        },
        VakinainenKotimainenLahiosoite: {
          LahiosoiteS: 'Mannerheimintie 1',
          Postinumero: postcode,
          PostitoimipaikkaS: 'Helsinki',
          AsuminenAlkupvm: '2020-01-01',
          AsuminenLoppupvm: null,
        },
      },
    } as ActivatedYouthApplication['encrypted_handler_vtj_json'],
    ...overrides,
  };
};
