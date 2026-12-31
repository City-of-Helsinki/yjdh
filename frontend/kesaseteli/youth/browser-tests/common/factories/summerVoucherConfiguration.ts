import type SummerVoucherConfiguration from 'kesaseteli-shared/types/summer-voucher-configuration';
import type { Language } from 'shared/i18n/i18n';

import {
  DEFAULT_SUMMER_VOUCHER_CONFIGURATION_VALUES,
  TARGET_GROUPS_BY_LANGUAGE,
} from '../data/summerVoucherConfiguration';

export const createSummerVoucherConfiguration = ({
  lang = 'fi',
  ...overrides
}: Partial<SummerVoucherConfiguration> & {
  lang?: Language;
} = {}): SummerVoucherConfiguration => ({
  year: new Date().getFullYear(),
  ...DEFAULT_SUMMER_VOUCHER_CONFIGURATION_VALUES,
  target_groups: TARGET_GROUPS_BY_LANGUAGE[lang],
  ...overrides,
});
