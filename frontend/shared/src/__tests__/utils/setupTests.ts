import { webcrypto } from 'node:crypto';

// Polyfill structuredClone for jsdom
if (typeof globalThis.structuredClone === 'undefined') {
  globalThis.structuredClone = (obj: any) => {
    return JSON.parse(JSON.stringify(obj));
  };
}

if (typeof globalThis.crypto === 'undefined') {
  Object.defineProperty(globalThis, 'crypto', {
    value: webcrypto,
  });
}

import '@testing-library/jest-dom';

import { toHaveNoViolations } from 'jest-axe';
import nock from 'nock';
import JEST_TIMEOUT from 'shared/__tests__/utils/jest-timeout';
import { isString } from 'shared/utils/type-guards';

// Prevent unit tests from making real network requests (e.g. hitting a running
// local Django server when a hook or component is missing a mock).
nock.disableNetConnect();

jest.setTimeout(JEST_TIMEOUT);
expect.extend(toHaveNoViolations);

jest.mock('next/router', () => jest.requireActual('next-router-mock'));

// Next.js 15's useRouter throws if RouterContext is null.
// Mock the shared-runtime context to provide the mock router as fallback.
jest.mock('next/dist/shared/lib/router-context.shared-runtime', () => {
  const React = require('react');
  const mock = require('next-router-mock');
  return { RouterContext: React.createContext(mock.default) };
});

/* eslint-disable no-console */
const originalWarn = console.warn;
const originalError = console.error;
const originalInfo = console.info;
/* eslint-enable no-console */

const messagesToIgnore = [
  'Warning: You seem to have overlapping act() calls, this is not supported',
  'When testing, code that causes React state updates should be wrapped into act(...)',
  'An update to',
  'Decide between using a controlled or uncontrolled Downshift element for the lifetime of the component',
  'Using ReactElement as a label is against good usability and accessibility practices. Please prefer plain strings.',
  'downshift: A component has changed the uncontrolled prop',
  'ReactDOM.render is no longer supported in React 18',
  'All radio buttons in a SelectionGroup are unchecked',
  'Could not parse CSS stylesheet',
  'i18next is made possible by our own product, Locize',
  'Support for defaultProps will be removed from function components',
  'AxiosError',
];

const stringifyArg = (arg: unknown): string => {
  if (isString(arg)) {
    return arg;
  }

  if (arg instanceof Error) {
    return arg.name ? `${arg.name}: ${arg.message}` : arg.message;
  }

  if (arg && typeof arg === 'object') {
    const message = Reflect.get(arg, 'message');
    if (isString(message)) {
      return message;
    }
  }

  return '';
};

// Directly replace console methods instead of using jest.spyOn so that
// jest's reporter does not capture and redisplay the suppressed messages.
const createFilter =
  (original: (...data: unknown[]) => void) =>
  (...args: unknown[]) => {
    const message = args
      .map((arg) => stringifyArg(arg))
      .filter((value) => value.length > 0)
      .join(' | ');

    if (
      message.length > 0 &&
      messagesToIgnore.some((msg) => message.includes(msg))
    ) {
      return;
    }
    original.apply(console, args);
  };

// Apply filters immediately (not in beforeAll) so they catch errors
// that fire during module initialization (e.g. jsdom CSS parse errors from HDS React).
console.warn = createFilter(originalWarn);
console.error = createFilter(originalError);
console.info = createFilter(originalInfo);

beforeAll(() => {
  nock.disableNetConnect();
  console.warn = createFilter(originalWarn);
  console.error = createFilter(originalError);
  console.info = createFilter(originalInfo);
});

if (typeof window.ResizeObserver === 'undefined') {
  class ResizeObserver {
    observe(): void {}
    unobserve(): void {}
    disconnect(): void {}
  }

  // Provide the API both on window and global for libraries accessing either.
  window.ResizeObserver = ResizeObserver;
  global.ResizeObserver = ResizeObserver;
  globalThis.ResizeObserver = ResizeObserver;
}

if (typeof Element.prototype.scrollIntoView !== 'function') {
  Element.prototype.scrollIntoView = jest.fn();
}

window.scrollTo = jest.fn();

afterAll(() => {
  console.warn = originalWarn;
  console.error = originalError;
  console.info = originalInfo;
});
