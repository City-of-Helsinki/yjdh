import { QueryClientProvider } from '@tanstack/react-query';
import { renderHook, waitFor } from '@testing-library/react';
import { BackendEndpoint } from 'kesaseteli-shared/backend-api/backend-api';
import nock from 'nock';
import React from 'react';
import createAxiosTestContext from 'shared/__tests__/utils/create-axios-test-context';
import createReactQueryTestClient from 'shared/__tests__/utils/react-query/create-react-query-test-client';
import BackendAPIProvider from 'shared/backend-api/BackendAPIProvider';
import useErrorHandler from 'shared/hooks/useErrorHandler';

import useMessageTemplatesQuery from '../useMessageTemplatesQuery';

jest.mock('shared/hooks/useErrorHandler', () => ({
  __esModule: true,
  default: jest.fn(),
}));

const API_BASE_TEST_URL = 'https://kesaseteli-api-unit-test.invalid';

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
        heading: 'Employer Template 1',
        text: 'Employer text 1',
        target_group: 'employer',
        language: 'fi',
      },
    ];

    nock(API_BASE_TEST_URL)
      .get(BackendEndpoint.TEMPLATES)
      .query({ target_group: 'employer' })
      .reply(200, mockTemplates);

    const { result } = renderHook(
      () => useMessageTemplatesQuery('employer'),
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
        heading: 'Employer Template FI',
        text: 'Employer text FI',
        target_group: 'employer',
        language: 'fi',
      },
    ];

    nock(API_BASE_TEST_URL)
      .get(BackendEndpoint.TEMPLATES)
      .query({ lang: 'fi', target_group: 'employer' })
      .reply(200, mockTemplates);

    const { result } = renderHook(
      () => useMessageTemplatesQuery('employer', 'fi'),
      { wrapper }
    );

    await waitFor(() => expect(result.current.isSuccess).toBe(true));
    expect(result.current.data).toEqual(mockTemplates);
    expect(nock.isDone()).toBe(true);
  });

  it('fetches youth message templates successfully', async () => {
    const mockTemplates = [
      {
        id: '2',
        heading: 'Youth Template 1',
        text: 'Youth text 1',
        target_group: 'youth',
        language: 'fi',
      },
    ];

    nock(API_BASE_TEST_URL)
      .get(BackendEndpoint.TEMPLATES)
      .query({ target_group: 'youth' })
      .reply(200, mockTemplates);

    const { result } = renderHook(
      () => useMessageTemplatesQuery('youth'),
      { wrapper }
    );

    await waitFor(() => expect(result.current.isSuccess).toBe(true));
    expect(result.current.data).toEqual(mockTemplates);
    expect(nock.isDone()).toBe(true);
  });

  it('calls useErrorHandler on query failure', async () => {
    nock(API_BASE_TEST_URL)
      .get(BackendEndpoint.TEMPLATES)
      .query({ target_group: 'employer' })
      .reply(500, 'server error');

    const { result } = renderHook(
      () => useMessageTemplatesQuery('employer'),
      { wrapper }
    );

    await waitFor(() => expect(result.current.isError).toBe(true));
    expect(mockErrorHandler).toHaveBeenCalled();
    expect(nock.isDone()).toBe(true);
  });
});
