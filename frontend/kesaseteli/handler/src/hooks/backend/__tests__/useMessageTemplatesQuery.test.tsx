import { QueryClientProvider } from '@tanstack/react-query';
import { renderHook, waitFor } from '@testing-library/react';
import { MessageTargetGroup } from 'kesaseteli/handler/types/template';
import { BackendEndpoint } from 'kesaseteli-shared/backend-api/backend-api';
import nock from 'nock';
import React from 'react';
import createAxiosTestContext from 'shared/__tests__/utils/create-axios-test-context';
import createReactQueryTestClient from 'shared/__tests__/utils/react-query/create-react-query-test-client';
import BackendAPIProvider from 'shared/backend-api/BackendAPIProvider';
import useErrorHandler from 'shared/hooks/useErrorHandler';
import { DEFAULT_LANGUAGE, SUPPORTED_LANGUAGES } from 'shared/i18n/i18n';

import useMessageTemplatesQuery from '../useMessageTemplatesQuery';

jest.mock('shared/hooks/useErrorHandler', () => ({
  __esModule: true,
  default: jest.fn(),
}));

const API_BASE_TEST_URL = 'https://kesaseteli-api-unit-test.invalid';
const LOCALIZED_LANGUAGES = SUPPORTED_LANGUAGES.filter(
  (lang) => lang !== DEFAULT_LANGUAGE
);
const [SWEDISH, ENGLISH] = LOCALIZED_LANGUAGES;

describe('useMessageTemplatesQuery', () => {
  const axios = createAxiosTestContext(API_BASE_TEST_URL);
  const queryClient = createReactQueryTestClient(axios, API_BASE_TEST_URL);
  const mockErrorHandler = jest.fn();

  const wrapper: React.FC<{ children: React.ReactNode }> = ({ children }) => (
    <BackendAPIProvider baseURL={API_BASE_TEST_URL}>
      <QueryClientProvider client={queryClient}>{children}</QueryClientProvider>
    </BackendAPIProvider>
  );

  beforeAll(() => {
    nock.disableNetConnect();
  });
  afterAll(() => {
    nock.enableNetConnect();
  });
  beforeEach(() => {
    queryClient.clear();
    nock.cleanAll();
    (useErrorHandler as jest.Mock).mockReturnValue(mockErrorHandler);
    jest.clearAllMocks();
  });

  it('fetches employer message templates successfully', async () => {
    const mockTemplates = [
      {
        id: '1',
        tag: 'employer_tag_1',
        heading: 'Employer Template 1',
        text: 'Employer text 1',
        target_group: MessageTargetGroup.EMPLOYER,
        language: DEFAULT_LANGUAGE,
      },
    ];

    nock(API_BASE_TEST_URL)
      .get(BackendEndpoint.TEMPLATES)
      .query({ target_group: MessageTargetGroup.EMPLOYER })
      .reply(200, mockTemplates);

    const { result } = renderHook(
      () => useMessageTemplatesQuery(MessageTargetGroup.EMPLOYER),
      { wrapper }
    );

    await waitFor(() => expect(result.current.isSuccess).toBe(true));
    expect(result.current.data).toEqual(mockTemplates);
    expect(nock.isDone()).toBe(true);
  });

  it('fetches templates with language parameter when provided', async () => {
    const mockTemplates = [
      {
        id: '1',
        tag: 'employer_tag_fi',
        heading: 'Employer Template FI',
        text: 'Employer text FI',
        target_group: MessageTargetGroup.EMPLOYER,
        language: DEFAULT_LANGUAGE,
      },
    ];

    nock(API_BASE_TEST_URL)
      .get(BackendEndpoint.TEMPLATES)
      .query({
        lang: DEFAULT_LANGUAGE,
        target_group: MessageTargetGroup.EMPLOYER,
      })
      .reply(200, mockTemplates);

    const { result } = renderHook(
      () =>
        useMessageTemplatesQuery(MessageTargetGroup.EMPLOYER, DEFAULT_LANGUAGE),
      { wrapper }
    );

    await waitFor(() => expect(result.current.isSuccess).toBe(true));
    expect(result.current.data).toEqual(mockTemplates);
    expect(nock.isDone()).toBe(true);
  });

  it.each(LOCALIZED_LANGUAGES)(
    'fetches Finnish templates when the %s catalog is empty',
    async (lang) => {
      const finnishTemplates = [
        {
          id: 'fi-template',
          tag: 'finnish_tag',
          heading: 'Finnish template',
          text: 'Finnish text',
          target_group: MessageTargetGroup.EMPLOYER,
          language: DEFAULT_LANGUAGE,
        },
      ];

      nock(API_BASE_TEST_URL)
        .get(BackendEndpoint.TEMPLATES)
        .query({ lang, target_group: MessageTargetGroup.EMPLOYER })
        .reply(200, []);
      nock(API_BASE_TEST_URL)
        .get(BackendEndpoint.TEMPLATES)
        .query({
          lang: DEFAULT_LANGUAGE,
          target_group: MessageTargetGroup.EMPLOYER,
        })
        .reply(200, finnishTemplates);

      const { result } = renderHook(
        () => useMessageTemplatesQuery(MessageTargetGroup.EMPLOYER, lang),
        { wrapper }
      );

      await waitFor(() => expect(result.current.isSuccess).toBe(true));
      expect(result.current.data).toEqual(finnishTemplates);
      expect(nock.isDone()).toBe(true);
    }
  );

  it('uses localized templates without requesting Finnish templates', async () => {
    const localizedTemplates = [
      {
        id: 'sv-template',
        tag: 'swedish_tag',
        heading: 'Swedish template',
        text: 'Swedish text',
        target_group: MessageTargetGroup.EMPLOYER,
        language: SWEDISH,
      },
    ];

    nock(API_BASE_TEST_URL)
      .get(BackendEndpoint.TEMPLATES)
      .query({ lang: SWEDISH, target_group: MessageTargetGroup.EMPLOYER })
      .reply(200, localizedTemplates);

    const { result } = renderHook(
      () => useMessageTemplatesQuery(MessageTargetGroup.EMPLOYER, SWEDISH),
      { wrapper }
    );

    await waitFor(() => expect(result.current.isSuccess).toBe(true));
    expect(result.current.data).toEqual(localizedTemplates);
    expect(nock.isDone()).toBe(true);
  });

  it('keeps an empty Finnish catalog empty after an empty localized response', async () => {
    nock(API_BASE_TEST_URL)
      .get(BackendEndpoint.TEMPLATES)
      .query({ lang: ENGLISH, target_group: MessageTargetGroup.EMPLOYER })
      .reply(200, []);
    nock(API_BASE_TEST_URL)
      .get(BackendEndpoint.TEMPLATES)
      .query({
        lang: DEFAULT_LANGUAGE,
        target_group: MessageTargetGroup.EMPLOYER,
      })
      .reply(200, []);

    const { result } = renderHook(
      () => useMessageTemplatesQuery(MessageTargetGroup.EMPLOYER, ENGLISH),
      { wrapper }
    );

    await waitFor(() => expect(result.current.isSuccess).toBe(true));
    expect(result.current.data).toEqual([]);
    expect(nock.isDone()).toBe(true);
  });

  it('does not request Finnish templates when the localized request fails', async () => {
    nock(API_BASE_TEST_URL)
      .get(BackendEndpoint.TEMPLATES)
      .query({ lang: SWEDISH, target_group: MessageTargetGroup.EMPLOYER })
      .reply(500, 'server error');

    const { result } = renderHook(
      () => useMessageTemplatesQuery(MessageTargetGroup.EMPLOYER, SWEDISH),
      { wrapper }
    );

    await waitFor(() => expect(result.current.isError).toBe(true));
    expect(mockErrorHandler).toHaveBeenCalled();
    expect(nock.isDone()).toBe(true);
  });

  it('fetches youth message templates successfully', async () => {
    const mockTemplates = [
      {
        id: '2',
        tag: 'youth_tag_1',
        heading: 'Youth Template 1',
        text: 'Youth text 1',
        target_group: MessageTargetGroup.YOUTH,
        language: DEFAULT_LANGUAGE,
      },
    ];

    nock(API_BASE_TEST_URL)
      .get(BackendEndpoint.TEMPLATES)
      .query({ target_group: MessageTargetGroup.YOUTH })
      .reply(200, mockTemplates);

    const { result } = renderHook(
      () => useMessageTemplatesQuery(MessageTargetGroup.YOUTH),
      { wrapper }
    );

    await waitFor(() => expect(result.current.isSuccess).toBe(true));
    expect(result.current.data).toEqual(mockTemplates);
    expect(nock.isDone()).toBe(true);
  });

  it('calls useErrorHandler on query failure', async () => {
    nock(API_BASE_TEST_URL)
      .get(BackendEndpoint.TEMPLATES)
      .query({ target_group: MessageTargetGroup.EMPLOYER })
      .reply(500, 'server error');

    const { result } = renderHook(
      () => useMessageTemplatesQuery(MessageTargetGroup.EMPLOYER),
      { wrapper }
    );

    await waitFor(() => expect(result.current.isError).toBe(true));
    expect(mockErrorHandler).toHaveBeenCalled();
    expect(nock.isDone()).toBe(true);
  });
});
