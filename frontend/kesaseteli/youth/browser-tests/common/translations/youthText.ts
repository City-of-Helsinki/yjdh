import type { Language } from 'shared/i18n/i18n';

import enTranslations from '../../../public/locales/en/common.json';
import fiTranslations from '../../../public/locales/fi/common.json';
import svTranslations from '../../../public/locales/sv/common.json';

type InterpolationValues = Record<string, string | number>;

const TRANSLATIONS_BY_LANGUAGE: Record<Language, Record<string, unknown>> = {
  fi: fiTranslations as unknown as Record<string, unknown>,
  sv: svTranslations as unknown as Record<string, unknown>,
  en: enTranslations as unknown as Record<string, unknown>,
};

const getNestedValue = (
  source: Record<string, unknown>,
  keyPath: string
): unknown => {
  let currentValue: unknown = source;
  for (const segment of keyPath.split('.')) {
    if (
      currentValue &&
      typeof currentValue === 'object' &&
      segment in currentValue
    ) {
      currentValue = (currentValue as Record<string, unknown>)[segment];
    } else {
      return null;
    }
  }
  return currentValue;
};

/**
 * Resolves a Youth UI translation string directly from
 * `public/locales/{fi,sv,en}/common.json` so Playwright locators and assertions
 * stay coupled to the application's single source of truth.
 */
export const getYouthText = (
  translationKey: string,
  {
    lang = 'fi',
    values,
  }: {
    lang?: Language;
    values?: InterpolationValues;
  } = {}
): string => {
  const normalizedKey = translationKey.replace(/^common:/, '');
  const resolvedValue = getNestedValue(
    TRANSLATIONS_BY_LANGUAGE[lang],
    normalizedKey
  );

  if (typeof resolvedValue !== 'string') {
    throw new TypeError(
      `Missing "${lang}" translation string for key "${translationKey}" in public/locales/${lang}/common.json`
    );
  }

  if (!values) {
    return resolvedValue;
  }

  return Object.entries(values).reduce(
    (text, [placeholder, value]) =>
      text.replace(
        new RegExp(`\\{\\{\\s*${placeholder}\\s*\\}\\}`, 'g'),
        String(value)
      ),
    resolvedValue
  );
};

export const getYouthFinnishText = (
  translationKey: string,
  values?: InterpolationValues
): string => getYouthText(translationKey, { lang: 'fi', values });
