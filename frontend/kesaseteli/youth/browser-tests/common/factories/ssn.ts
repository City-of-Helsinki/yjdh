import { FinnishSSN } from 'finnish-ssn';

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
