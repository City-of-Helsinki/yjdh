import type SummerVoucherConfiguration from '@frontend/kesaseteli-shared/src/types/summer-voucher-configuration';

import {
  DEFAULT_SUMMER_VOUCHER_CONFIGURATION_VALUES,
  DEFAULT_TARGET_GROUPS,
} from '../data/summerVoucherConfiguration';

const CURRENT_YEAR = new Date().getFullYear();

export const createSummerVoucherConfigurationResponse = (
  year: number = CURRENT_YEAR
): SummerVoucherConfiguration[] => [
  {
    year,
    ...DEFAULT_SUMMER_VOUCHER_CONFIGURATION_VALUES,
    target_groups: DEFAULT_TARGET_GROUPS.map((group) => ({ ...group })),
  },
];
