import finnishTranslations from '../../../public/locales/fi/common.json';

type InterpolationValues = Record<string, string | number>;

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
 * Resolves a Finnish UI translation string directly from `public/locales/fi/common.json`
 * so Playwright locators and assertions stay coupled to the application's single source
 * of truth instead of duplicating hardcoded Finnish copy.
 */
export const getEmployerFinnishText = (
  translationKey: string,
  interpolationValues?: InterpolationValues
): string => {
  const normalizedKey = translationKey.replace(/^common:/, '');
  const resolvedValue = getNestedValue(
    finnishTranslations as unknown as Record<string, unknown>,
    normalizedKey
  );

  if (typeof resolvedValue !== 'string') {
    throw new TypeError(
      `Missing Finnish translation string for key "${translationKey}" in public/locales/fi/common.json`
    );
  }

  if (!interpolationValues) {
    return resolvedValue;
  }

  return Object.entries(interpolationValues).reduce(
    (text, [placeholder, value]) =>
      text.replaceAll(`{{${placeholder}}}`, String(value)),
    resolvedValue
  );
};
