/* eslint-disable scanjs-rules/property_sessionStorage, scanjs-rules/identifier_sessionStorage */
import { screen, within } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import { EmployerApplicationRejectionReason } from 'kesaseteli/handler/constants/rejection-reasons';
import renderComponent from 'kesaseteli-shared/__tests__/utils/components/render-component';
import { EmployerApplicationStatus } from 'kesaseteli-shared/constants/employer-application-status';
import React from 'react';

import useEmployerApplicationsListQuery from '../../../hooks/backend/useEmployerApplicationsListQuery';
import PaymentApprovalList from '../PaymentApprovalList';

jest.mock('../../../hooks/backend/useEmployerApplicationsListQuery');
const mockUseQuery = useEmployerApplicationsListQuery as jest.Mock;

jest.mock('../../../hooks/backend/useApproverAcceptForPaymentMutation', () =>
  jest.fn(() => ({
    mutate: jest.fn(),
    isPending: false,
  }))
);

const mockRejectMutate = jest.fn();
jest.mock('../../../hooks/backend/useApproverRejectMutation', () =>
  jest.fn(() => ({
    mutate: mockRejectMutate,
    isPending: false,
  }))
);

jest.mock('../../../hooks/backend/useApproverReturnToHandlerMutation', () =>
  jest.fn(() => ({
    mutate: jest.fn(),
    isPending: false,
  }))
);

jest.mock('../../../hooks/backend/useApproverReturnToReviewMutation', () =>
  jest.fn(() => ({
    mutate: jest.fn(),
    isPending: false,
  }))
);

const mockPendingApps = [
  {
    id: 'pending-1',
    company: { name: 'Company Pending Oy', business_id: '1234567-8' },
    status: EmployerApplicationStatus.PAYMENT_REVIEW,
    summer_vouchers: [],
  },
];

const mockProcessedApps = [
  {
    id: 'processed-1',
    company: { name: 'Company Processed Oy', business_id: '8765432-1' },
    status: EmployerApplicationStatus.ACCEPTED_FOR_PAYMENT,
    summer_vouchers: [],
  },
];

describe('PaymentApprovalList', () => {
  beforeEach(() => {
    window.sessionStorage.clear();
    mockUseQuery.mockImplementation((params) => {
      if (
        params?.status?.includes(
          EmployerApplicationStatus.ACCEPTED_FOR_PAYMENT
        ) ||
        params?.status?.includes(
          EmployerApplicationStatus.RECEIVED_BY_PAYMENT_SYSTEM
        ) ||
        params?.status?.includes(EmployerApplicationStatus.REJECTED) ||
        params?.status?.includes(EmployerApplicationStatus.CANCELLED)
      ) {
        return {
          data: { count: 1, results: mockProcessedApps },
          isLoading: false,
        };
      }
      if (params?.status?.includes(EmployerApplicationStatus.PAYMENT_REVIEW)) {
        return {
          data: { count: 1, results: mockPendingApps },
          isLoading: false,
        };
      }
      return {
        data: { count: 0, results: [] },
        isLoading: false,
      };
    });
  });

  it('renders 3 tabs with their counts', () => {
    renderComponent(<PaymentApprovalList />);
    expect(screen.getByText(/Käsiteltävät \(1\)/)).toBeInTheDocument();
    expect(screen.getByText(/Käsitellyt \(1\)/)).toBeInTheDocument();
    expect(screen.getByText(/Maksuvirheet \(0\)/)).toBeInTheDocument();
  });

  it('clears row selection when status filter is modified on the processed tab', async () => {
    renderComponent(<PaymentApprovalList />);

    // Switch to Processed tab
    await userEvent.click(screen.getByText(/Käsitellyt \(1\)/));
    expect(screen.getByText('Company Processed Oy')).toBeInTheDocument();

    const returnToReviewButton = screen.getByRole('button', {
      name: /palauta valitut maksatuksen tarkistukseen/i,
    });
    // Initially disabled because no rows are selected
    expect(returnToReviewButton).toBeDisabled();

    // Select the processed application row checkbox
    const rowCheckbox = screen.getByRole('checkbox', {
      name: /rivin valinta/i,
    });
    await userEvent.click(rowCheckbox);

    // Button should now be enabled
    expect(returnToReviewButton).toBeEnabled();

    // Open status filter dropdown and deselect a status to trigger filter change
    const combobox = screen.getByRole('combobox', { name: /tila/i });
    await userEvent.click(combobox);

    const listbox = screen.getByRole('listbox');
    await userEvent.click(within(listbox).getByText(/hyväksytty maksuun/i));

    // After filter change, row selection must be cleared and the button must be disabled
    expect(returnToReviewButton).toBeDisabled();
  });

  it('requires a rejection reason when bulk rejecting pending applications', async () => {
    mockRejectMutate.mockClear();
    renderComponent(<PaymentApprovalList />);

    const rowCheckbox = screen.getByRole('checkbox', {
      name: /rivin valinta/i,
    });
    await userEvent.click(rowCheckbox);

    await userEvent.click(
      screen.getByRole('button', { name: /hylkää valitut/i })
    );

    const dialog = screen.getByRole('dialog');
    const submitBtn = within(dialog).getByRole('button', {
      name: /hylkää valitut/i,
    });
    expect(submitBtn).toBeDisabled();

    await userEvent.click(
      within(dialog).getByLabelText(/työnantajalla verovelkaa/i)
    );
    expect(submitBtn).toBeEnabled();

    await userEvent.click(submitBtn);
    expect(mockRejectMutate).toHaveBeenCalledWith({
      applicationIds: ['pending-1'],
      rejectionReason: EmployerApplicationRejectionReason.TAX_DEBT,
    });
  });

  it('does not submit when cancelling bulk reject dialog and resets reason on reopen', async () => {
    mockRejectMutate.mockClear();
    renderComponent(<PaymentApprovalList />);

    await userEvent.click(
      screen.getByRole('checkbox', { name: /rivin valinta/i })
    );
    await userEvent.click(
      screen.getByRole('button', { name: /hylkää valitut/i })
    );

    const dialog = screen.getByRole('dialog');
    await userEvent.click(
      within(dialog).getByLabelText(/työnantajalla verovelkaa/i)
    );
    await userEvent.click(
      within(dialog).getByRole('button', { name: /peruuta/i })
    );

    expect(mockRejectMutate).not.toHaveBeenCalled();
    expect(screen.queryByRole('dialog')).not.toBeInTheDocument();

    // Reopen and verify the radio selection was reset
    await userEvent.click(
      screen.getByRole('button', { name: /hylkää valitut/i })
    );
    const reopenedDialog = screen.getByRole('dialog');
    expect(
      within(reopenedDialog).getByRole('button', { name: /hylkää valitut/i })
    ).toBeDisabled();
  });
});

/* eslint-enable scanjs-rules/property_sessionStorage, scanjs-rules/identifier_sessionStorage */
