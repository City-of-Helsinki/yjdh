import { act, screen, waitFor } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import useApplicationQuery from 'kesaseteli/employer/hooks/backend/useApplicationQuery';
import useExternalMessagesQuery from 'kesaseteli/employer/hooks/backend/useExternalMessagesQuery';
import useMarkMessagesReadMutation from 'kesaseteli/employer/hooks/backend/useMarkMessagesReadMutation';
import useUnreadMessagesCountQuery from 'kesaseteli/employer/hooks/backend/useUnreadMessagesCountQuery';
import { EmployerApplicationDetail } from 'kesaseteli/employer/pages/applications/[id]';
import type HandlerEmployerApplication from 'kesaseteli/employer/types/HandlerEmployerApplication';
import renderComponent from 'kesaseteli-shared/__tests__/utils/components/render-component';
import FakeObjectFactory from 'kesaseteli-shared/__tests__/utils/FakeObjectFactory';
import React from 'react';

jest.mock('kesaseteli/employer/hooks/backend/useApplicationQuery', () => ({
  __esModule: true,
  default: jest.fn(),
}));
jest.mock('kesaseteli/employer/hooks/backend/useExternalMessagesQuery', () => ({
  __esModule: true,
  default: jest.fn(),
}));
jest.mock('kesaseteli/employer/hooks/backend/useMarkMessagesReadMutation', () => ({
  __esModule: true,
  default: jest.fn(),
}));
jest.mock('kesaseteli/employer/hooks/backend/useUnreadMessagesCountQuery', () => ({
  __esModule: true,
  default: jest.fn(),
}));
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

const mockUseApplicationQuery = jest.mocked(useApplicationQuery);
const mockUseExternalMessagesQuery = jest.mocked(useExternalMessagesQuery);
const mockUseMarkMessagesReadMutation = jest.mocked(
  useMarkMessagesReadMutation
);
const mockUseUnreadMessagesCountQuery = jest.mocked(useUnreadMessagesCountQuery);
const markMessagesRead = jest.fn();
const refetchMessages = jest.fn();
const fakeObjectFactory = new FakeObjectFactory();
const application = fakeObjectFactory.fakeHandlerEmployerApplication({
  id: 'app-1',
  summer_vouchers: [fakeObjectFactory.fakeHandlerSummerVoucher()],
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
    } as never);
    mockUseMarkMessagesReadMutation.mockReturnValue({
      mutate: markMessagesRead,
    } as never);
    mockUseUnreadMessagesCountQuery.mockReturnValue({
      data: { count: 1 },
    } as never);
  });

  it('uses the communication path for 404 detail while hiding stale detail data', async () => {
    const handlerMessage = {
      id: 'message-1',
      content: 'Message from handler',
      author_name: 'Handler',
      created_at: '2024-06-02T12:00:00Z',
      from_employer: false,
    };
    refetchMessages.mockResolvedValue({
      data: [handlerMessage],
      isSuccess: true,
    });
    mockUseExternalMessagesQuery.mockReturnValue({
      data: [handlerMessage],
      isSuccess: true,
      isError: false,
      refetch: refetchMessages,
    } as never);
    mockUseApplicationQuery.mockReturnValue({
      data: {
        company: { name: 'Private company details' },
        summer_vouchers: [],
      } as unknown as HandlerEmployerApplication,
      error: {
        isAxiosError: true,
        response: { status: 404 },
      } as never,
      isError: true,
      isLoading: false,
      isSuccess: false,
    } as never);

    renderComponent(<EmployerApplicationDetail />);

    expect(await screen.findByText('Message from handler')).toBeInTheDocument();
    expect(screen.getByRole('textbox')).toBeInTheDocument();
    expect(screen.queryByText('Private company details')).not.toBeInTheDocument();
    await waitFor(() => expect(markMessagesRead).toHaveBeenCalled());
    expect(refetchMessages).toHaveBeenCalled();
  });

  it('does not show communication controls when messaging access is denied', async () => {
    refetchMessages.mockResolvedValue({ isSuccess: false });
    mockUseExternalMessagesQuery.mockReturnValue({
      data: [{ id: 'cached', content: 'Cached private message' }],
      isSuccess: false,
      isError: true,
      refetch: refetchMessages,
    } as never);
    mockUseApplicationQuery.mockReturnValue({
      error: { isAxiosError: true, response: { status: 404 } } as never,
      isError: true,
      isLoading: false,
      isSuccess: false,
    } as never);

    renderComponent(<EmployerApplicationDetail />);

    expect(await screen.findByText('Hakemusta ei löytynyt')).toBeInTheDocument();
    expect(screen.queryByRole('textbox')).not.toBeInTheDocument();
    expect(screen.queryByText('Cached private message')).not.toBeInTheDocument();
    expect(markMessagesRead).not.toHaveBeenCalled();
  });

  it('keeps the normal detail view for successful detail queries', () => {
    mockUseApplicationQuery.mockReturnValue({
      data: {
        id: 'app-1',
        summer_vouchers: [],
      } as unknown as HandlerEmployerApplication,
      isError: false,
      isLoading: false,
      isSuccess: true,
    } as never);

    renderComponent(<EmployerApplicationDetail />);

    expect(screen.getByTestId('no-vouchers')).toBeInTheDocument();
    expect(refetchMessages).not.toHaveBeenCalled();
  });

  it('does not use messaging fallback for non-404 detail errors', () => {
    mockUseApplicationQuery.mockReturnValue({
      error: { isAxiosError: true, response: { status: 500 } } as never,
      isError: true,
      isLoading: false,
      isSuccess: false,
    } as never);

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
        ? ({
            error: { isAxiosError: true, response: { status: 404 } },
            isError: true,
            isLoading: false,
            isSuccess: false,
          } as never)
        : ({
            data: application,
            isError: false,
            isLoading: false,
            isSuccess: true,
          } as never)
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
