import { UseQueryResult } from '@tanstack/react-query';
import { act, screen, waitFor } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import { AxiosError, AxiosHeaders, InternalAxiosRequestConfig } from 'axios';
import type useApplicationQuery from 'kesaseteli/employer/hooks/backend/useApplicationQuery';
import type useExternalMessagesQuery from 'kesaseteli/employer/hooks/backend/useExternalMessagesQuery';
import type useMarkMessagesReadMutation from 'kesaseteli/employer/hooks/backend/useMarkMessagesReadMutation';
import type useUnreadMessagesCountQuery from 'kesaseteli/employer/hooks/backend/useUnreadMessagesCountQuery';
import { EmployerApplicationDetail } from 'kesaseteli/employer/pages/applications/[id]';
import type HandlerEmployerApplication from 'kesaseteli/employer/types/HandlerEmployerApplication';
import {
  HandlerNote,
  NoteTargetType,
  NoteType,
} from 'kesaseteli/employer/types/note';
import renderComponent from 'kesaseteli-shared/__tests__/utils/components/render-component';
import FakeObjectFactory from 'kesaseteli-shared/__tests__/utils/FakeObjectFactory';
import { EmployerApplicationStatus } from 'kesaseteli-shared/constants/employer-application-status';
import React from 'react';

type MockQueryResult<TData, TError = Error> = Partial<
  Omit<UseQueryResult<TData, TError>, 'refetch'>
> & {
  refetch?: () => Promise<MockQueryResult<TData, TError>>;
};

const mockUseApplicationQuery = jest.fn<
  Partial<UseQueryResult<HandlerEmployerApplication>>,
  Parameters<typeof useApplicationQuery>
>();
const mockUseExternalMessagesQuery = jest.fn<
  MockQueryResult<HandlerNote[]>,
  Parameters<typeof useExternalMessagesQuery>
>();
const mockUseMarkMessagesReadMutation = jest.fn<
  Partial<ReturnType<typeof useMarkMessagesReadMutation>>,
  Parameters<typeof useMarkMessagesReadMutation>
>();
const mockUseUnreadMessagesCountQuery = jest.fn<
  Partial<ReturnType<typeof useUnreadMessagesCountQuery>>,
  Parameters<typeof useUnreadMessagesCountQuery>
>();

jest.mock('kesaseteli/employer/hooks/backend/useApplicationQuery', () => ({
  __esModule: true,
  default: (...args: Parameters<typeof useApplicationQuery>) =>
    mockUseApplicationQuery(...args),
}));
jest.mock('kesaseteli/employer/hooks/backend/useExternalMessagesQuery', () => ({
  __esModule: true,
  default: (...args: Parameters<typeof useExternalMessagesQuery>) =>
    mockUseExternalMessagesQuery(...args),
}));
jest.mock(
  'kesaseteli/employer/hooks/backend/useMarkMessagesReadMutation',
  () => ({
    __esModule: true,
    default: (...args: Parameters<typeof useMarkMessagesReadMutation>) =>
      mockUseMarkMessagesReadMutation(...args),
  })
);
jest.mock(
  'kesaseteli/employer/hooks/backend/useUnreadMessagesCountQuery',
  () => ({
    __esModule: true,
    default: (...args: Parameters<typeof useUnreadMessagesCountQuery>) =>
      mockUseUnreadMessagesCountQuery(...args),
  })
);
const mockSendMessage = jest.fn();
jest.mock('kesaseteli/employer/hooks/backend/useSendMessageMutation', () => ({
  __esModule: true,
  default: () => ({ mutate: (...args: unknown[]) => mockSendMessage(...args) }),
}));
jest.mock('shared/hooks/useRouterQueryParam', () => ({
  __esModule: true,
  default: () => ({ value: 'app-1', isRouterLoading: false }),
}));
jest.mock('kesaseteli/employer/hooks/useMediaQuery', () => ({
  __esModule: true,
  default: () => false,
}));

const markMessagesRead = jest.fn<void, [void]>();
const refetchMessages = jest.fn<Promise<MockQueryResult<HandlerNote[]>>, []>();
const fakeObjectFactory = new FakeObjectFactory();
const application =
  fakeObjectFactory.fakeHandlerEmployerApplication<HandlerEmployerApplication>({
    id: 'app-1',
    status: EmployerApplicationStatus.SUBMITTED,
    summer_vouchers: [fakeObjectFactory.fakeHandlerSummerVoucher()],
  });

const createAxiosError = (status: number): AxiosError => {
  const config: InternalAxiosRequestConfig = {
    headers: new AxiosHeaders(),
  };

  return new AxiosError(
    `Request failed with status code ${status}`,
    undefined,
    config,
    undefined,
    {
      data: {},
      status,
      statusText: String(status),
      headers: {},
      config,
    }
  );
};

const createHandlerNote = (
  overrides: Partial<HandlerNote> = {}
): HandlerNote => ({
  id: 'message-1',
  content: 'Message from handler',
  author_username: 'handler',
  author_name: 'Handler',
  note_type: NoteType.EXTERNAL_MESSAGE,
  is_important: false,
  created_at: '2024-06-02T12:00:00Z',
  modified_at: '2024-06-02T12:00:00Z',
  target_type: NoteTargetType.EMPLOYER_APPLICATION,
  target_id: 'app-1',
  from_employer: false,
  ...overrides,
});

let detailIsUnavailable = false;
let setDetailUnavailableForTest: (unavailable: boolean) => void = () => {};

const RerenderableEmployerApplicationDetail: React.FC = () => {
  const [isUnavailable, setIsUnavailable] = React.useState(false);
  detailIsUnavailable = isUnavailable;
  setDetailUnavailableForTest = setIsUnavailable;

  return <EmployerApplicationDetail />;
};

describe('EmployerApplicationDetail', () => {
  beforeEach(() => {
    jest.clearAllMocks();
    detailIsUnavailable = false;
    setDetailUnavailableForTest = () => {};
    mockUseExternalMessagesQuery.mockReturnValue({
      data: [],
      isSuccess: true,
      isError: false,
      refetch: refetchMessages,
    });
    mockUseMarkMessagesReadMutation.mockReturnValue({
      mutate: markMessagesRead,
    });
    mockUseUnreadMessagesCountQuery.mockReturnValue({
      data: { count: 1 },
    });
  });

  it('uses the communication path for 404 detail while hiding stale detail data', async () => {
    const handlerMessage = createHandlerNote();
    refetchMessages.mockResolvedValue({
      data: [handlerMessage],
      isSuccess: true,
    });
    mockUseExternalMessagesQuery.mockReturnValue({
      data: [handlerMessage],
      isSuccess: true,
      isError: false,
      refetch: refetchMessages,
    });
    const staleApplication =
      fakeObjectFactory.fakeHandlerEmployerApplication<HandlerEmployerApplication>(
        {
          company: {
            ...fakeObjectFactory.fakeCompany,
            name: 'Private company details',
          },
          summer_vouchers: [],
        }
      );
    mockUseApplicationQuery.mockReturnValue({
      data: staleApplication,
      error: createAxiosError(404),
      isError: true,
      isLoading: false,
      isSuccess: false,
    });

    renderComponent(<EmployerApplicationDetail />);

    expect(await screen.findByText('Message from handler')).toBeInTheDocument();
    expect(screen.getByRole('textbox')).toBeInTheDocument();
    expect(
      screen.queryByText('Private company details')
    ).not.toBeInTheDocument();
    await waitFor(() => expect(markMessagesRead).toHaveBeenCalled());
    expect(refetchMessages).toHaveBeenCalled();
  });

  it('renders live messages when query data updates after access verification', async () => {
    const initialMessage = createHandlerNote();
    const sentMessage = createHandlerNote({
      id: 'message-2',
      content: 'Newly sent reply',
      author_name: 'Employer',
      from_employer: true,
    });
    let currentMessages = [initialMessage];
    refetchMessages.mockResolvedValue({
      data: currentMessages,
      isSuccess: true,
    });
    mockUseExternalMessagesQuery.mockImplementation(() => ({
      data: currentMessages,
      isSuccess: true,
      isError: false,
      refetch: refetchMessages,
    }));
    mockUseApplicationQuery.mockReturnValue({
      error: createAxiosError(404),
      isError: true,
      isLoading: false,
      isSuccess: false,
    });

    renderComponent(<RerenderableEmployerApplicationDetail />);
    expect(await screen.findByText('Message from handler')).toBeInTheDocument();

    currentMessages = [sentMessage, initialMessage];
    act(() => setDetailUnavailableForTest(true));
    expect(screen.getByText('Newly sent reply')).toBeInTheDocument();
  });

  it('does not show communication controls when messaging access is denied', async () => {
    refetchMessages.mockResolvedValue({ isSuccess: false });
    mockUseExternalMessagesQuery.mockReturnValue({
      data: [
        createHandlerNote({
          id: 'cached',
          content: 'Cached private message',
        }),
      ],
      isSuccess: true,
      isError: false,
      refetch: refetchMessages,
    });
    mockUseApplicationQuery.mockReturnValue({
      error: createAxiosError(404),
      isError: true,
      isLoading: false,
      isSuccess: false,
    });

    renderComponent(<EmployerApplicationDetail />);

    expect(
      await screen.findByText('Hakemusta ei löytynyt')
    ).toBeInTheDocument();
    expect(screen.queryByRole('textbox')).not.toBeInTheDocument();
    expect(
      screen.queryByText('Cached private message')
    ).not.toBeInTheDocument();
    expect(markMessagesRead).not.toHaveBeenCalled();
  });

  it('keeps the normal detail view for successful detail queries', () => {
    const emptyVoucherApplication =
      fakeObjectFactory.fakeHandlerEmployerApplication<HandlerEmployerApplication>(
        {
          id: 'app-1',
          summer_vouchers: [],
        }
      );
    mockUseApplicationQuery.mockReturnValue({
      data: emptyVoucherApplication,
      isError: false,
      isLoading: false,
      isSuccess: true,
    });

    renderComponent(<EmployerApplicationDetail />);

    expect(screen.getByTestId('no-vouchers')).toBeInTheDocument();
    expect(refetchMessages).not.toHaveBeenCalled();
  });

  it('does not use messaging fallback for non-404 detail errors', () => {
    mockUseApplicationQuery.mockReturnValue({
      error: createAxiosError(500),
      isError: true,
      isLoading: false,
      isSuccess: false,
    });

    renderComponent(<EmployerApplicationDetail />);

    expect(screen.getByText('Hakemusta ei löytynyt')).toBeInTheDocument();
    expect(refetchMessages).not.toHaveBeenCalled();
  });

  const startMessageDuringDetailTransition = async (): Promise<{
    callbacks: { onSuccess: () => void; onError: () => void }[];
    input: HTMLElement;
  }> => {
    const callbacks: { onSuccess: () => void; onError: () => void }[] = [];
    mockUseApplicationQuery.mockImplementation(() =>
      detailIsUnavailable
        ? {
            error: createAxiosError(404),
            isError: true,
            isLoading: false,
            isSuccess: false,
          }
        : {
            data: application,
            isError: false,
            isLoading: false,
            isSuccess: true,
          }
    );
    refetchMessages.mockResolvedValue({ data: [], isSuccess: true });
    mockSendMessage.mockImplementation((_payload, options) => {
      callbacks.push(options);
    });

    renderComponent(<RerenderableEmployerApplicationDetail />);
    const initialInput = screen.getByRole('textbox');
    await userEvent.type(initialInput, 'Original message');
    await userEvent.click(screen.getByRole('button', { name: /lähetä/i }));

    act(() => setDetailUnavailableForTest(true));

    return {
      callbacks,
      input: await screen.findByRole('textbox'),
    };
  };

  it('clears the submitted draft when a send succeeds after switching to messaging view', async () => {
    const { callbacks, input } = await startMessageDuringDetailTransition();

    expect(input).toHaveValue('Original message');
    act(() => callbacks[0].onSuccess());

    expect(input).toHaveValue('');
  });

  it('preserves edits made in messaging view while a send is pending', async () => {
    const { callbacks, input } = await startMessageDuringDetailTransition();

    await userEvent.type(input, ' with newer edits');
    act(() => callbacks[0].onSuccess());

    expect(input).toHaveValue('Original message with newer edits');
  });

  it('keeps the draft after a send fails during the view transition', async () => {
    const { callbacks, input } = await startMessageDuringDetailTransition();

    act(() => callbacks[0].onError());

    expect(input).toHaveValue('Original message');
  });
});
