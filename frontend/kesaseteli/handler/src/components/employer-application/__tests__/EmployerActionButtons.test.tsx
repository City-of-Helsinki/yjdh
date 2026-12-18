import { QueryClient, QueryClientProvider } from '@tanstack/react-query';
import { render, screen, waitFor } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import { EmployerApplicationRejectionReason } from 'kesaseteli/handler/constants/rejection-reasons';
import HandlerEmployerApplication from 'kesaseteli/handler/types/HandlerEmployerApplication';
import { EmployerApplicationStatus } from 'kesaseteli-shared/constants/employer-application-status';
import React from 'react';

import EmployerActionButtons from '../EmployerActionButtons';

jest.mock('next-i18next', () => ({
  useTranslation: () => ({ t: (key: string) => key }),
}));

const mockMutate = jest.fn();
let mockIsPending = false;
let lastMutationOptions: { onSuccess?: () => void } | undefined;
jest.mock(
  'kesaseteli/handler/hooks/backend/useCompleteEmployerApplicationQuery',
  () => ({
    __esModule: true,
    default: (_id: string, options?: { onSuccess?: () => void }) => {
      lastMutationOptions = options;
      return {
        isPending: mockIsPending,
        mutate: mockMutate,
      };
    },
  })
);

const mockConfirm = jest.fn();
jest.mock('shared/hooks/useConfirm', () => ({
  __esModule: true,
  default: () => ({
    confirm: mockConfirm,
  }),
}));

const mockUseAssignee = jest.fn();
jest.mock('kesaseteli/handler/hooks/useAssignee', () => ({
  __esModule: true,
  default: () => mockUseAssignee(),
}));

describe('EmployerActionButtons', () => {
  const queryClient = new QueryClient();
  const mockApplication = {
    id: 'test-app-id',
    status: EmployerApplicationStatus.APPLICATION_HANDLING,
    assignee: { name: 'Test User' },
  } as unknown as HandlerEmployerApplication;

  const renderComponent = (
    application: HandlerEmployerApplication = mockApplication,
    props: { disabled?: boolean; showNotification?: boolean } = {}
  ): void => {
    render(
      <QueryClientProvider client={queryClient}>
        <EmployerActionButtons application={application} {...props} />
      </QueryClientProvider>
    );
  };

  beforeEach(() => {
    jest.clearAllMocks();
    mockIsPending = false;
    lastMutationOptions = undefined;
  });

  it('renders correctly and buttons are disabled if not assignee', () => {
    mockUseAssignee.mockReturnValue({ isAssignee: false });
    renderComponent();

    expect(
      screen.getByText('common:handlerApplication.actionsTitle')
    ).toBeInTheDocument();

    const acceptBtn = screen.getByRole('button', {
      name: /common:handlerapplication.accept/i,
    });
    const rejectBtn = screen.getByRole('button', {
      name: /common:handlerapplication.reject/i,
    });

    expect(acceptBtn).toBeDisabled();
    expect(rejectBtn).toBeDisabled();
  });

  it('buttons are enabled if user is assignee', () => {
    mockUseAssignee.mockReturnValue({ isAssignee: true });
    renderComponent();

    const acceptBtn = screen.getByRole('button', {
      name: /common:handlerapplication.accept/i,
    });
    expect(acceptBtn).toBeEnabled();
  });

  it('calls confirm and mutate on accept', async () => {
    mockUseAssignee.mockReturnValue({ isAssignee: true });
    mockConfirm.mockResolvedValue(true);

    renderComponent();
    await userEvent.click(
      screen.getByRole('button', { name: /common:handlerapplication.accept/i })
    );

    expect(mockConfirm).toHaveBeenCalledWith(
      expect.objectContaining({
        header: 'common:dialog.accept.title',
      })
    );

    await waitFor(() => {
      expect(mockMutate).toHaveBeenCalledWith({ type: 'accept' });
    });
  });

  it('opens rejection reason dialog and submits selected reason on reject', async () => {
    mockUseAssignee.mockReturnValue({ isAssignee: true });

    renderComponent();
    await userEvent.click(
      screen.getByRole('button', { name: /common:handlerapplication.reject/i })
    );

    expect(
      screen.getByText('common:dialog.rejectEmployer.title')
    ).toBeInTheDocument();

    const reasonRadio = screen.getByLabelText(
      `common:employerRejectionReasons.${EmployerApplicationRejectionReason.EMPLOYMENT_CRITERIA_NOT_MET}`
    );
    await userEvent.click(reasonRadio);

    await userEvent.click(
      screen.getByRole('button', { name: /common:dialog\.reject\.submit/i })
    );

    await waitFor(() => {
      expect(mockMutate).toHaveBeenCalledWith({
        type: 'reject',
        rejection_reason:
          EmployerApplicationRejectionReason.EMPLOYMENT_CRITERIA_NOT_MET,
      });
    });
  });

  it('enables direct reject and disables accept on ERROR_IN_PAYMENT without assignee', async () => {
    mockUseAssignee.mockReturnValue({ isAssignee: false });

    const errorApp = {
      ...mockApplication,
      status: EmployerApplicationStatus.ERROR_IN_PAYMENT,
      assignee: null,
    } as unknown as HandlerEmployerApplication;

    renderComponent(errorApp, { disabled: true, showNotification: true });

    expect(
      screen.getByText(
        'common:handlerApplication.statusTooltip.employer.errorInPaymentActionHint'
      )
    ).toBeInTheDocument();

    const acceptBtn = screen.getByRole('button', {
      name: /common:handlerapplication.accept/i,
    });
    const rejectBtn = screen.getByRole('button', {
      name: /common:handlerapplication.reject/i,
    });

    expect(acceptBtn).toBeDisabled();
    expect(rejectBtn).toBeEnabled();

    await userEvent.click(rejectBtn);
    await userEvent.click(
      screen.getByLabelText(
        `common:employerRejectionReasons.${EmployerApplicationRejectionReason.PAYMENT_ERROR}`
      )
    );
    await userEvent.click(
      screen.getByRole('button', { name: /common:dialog\.reject\.submit/i })
    );

    await waitFor(() => {
      expect(mockMutate).toHaveBeenCalledWith({
        type: 'reject',
        rejection_reason: EmployerApplicationRejectionReason.PAYMENT_ERROR,
      });
    });

    lastMutationOptions?.onSuccess?.();
    await waitFor(() => {
      expect(
        screen.queryByText('common:dialog.rejectEmployer.title')
      ).not.toBeInTheDocument();
    });
  });

  it('disables Reject button on ERROR_IN_PAYMENT when mutation is pending', () => {
    mockUseAssignee.mockReturnValue({ isAssignee: false });
    mockIsPending = true;

    const errorApp = {
      ...mockApplication,
      status: EmployerApplicationStatus.ERROR_IN_PAYMENT,
      assignee: null,
    } as unknown as HandlerEmployerApplication;

    renderComponent(errorApp, { disabled: true, showNotification: true });

    const savingButtons = screen.getAllByRole('button', {
      name: /common:handlerapplication\.saving/i,
    });
    expect(savingButtons).toHaveLength(2);
    savingButtons.forEach((button) => {
      expect(button).toBeDisabled();
    });
  });
});
