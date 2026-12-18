import { render, screen } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import { EmployerApplicationRejectionReason } from 'kesaseteli/handler/constants/rejection-reasons';
import React from 'react';

import RejectEmployerApplicationDialog from '../RejectEmployerApplicationDialog';

jest.mock('next-i18next', () => ({
  useTranslation: () => ({ t: (key: string) => key }),
}));

describe('RejectEmployerApplicationDialog', () => {
  it('disables submit until a rejection reason is selected and submits chosen reason', async () => {
    const onClose = jest.fn();
    const onSubmit = jest.fn();

    render(
      <RejectEmployerApplicationDialog
        id="test-reject-dialog"
        isOpen
        onClose={onClose}
        onSubmit={onSubmit}
      />
    );

    const submitButton = screen.getByRole('button', {
      name: /common:dialog\.reject\.submit/i,
    });
    expect(submitButton).toBeDisabled();

    const paymentErrorRadio = screen.getByLabelText(
      `common:employerRejectionReasons.${EmployerApplicationRejectionReason.PAYMENT_ERROR}`
    );
    await userEvent.click(paymentErrorRadio);

    expect(submitButton).toBeEnabled();
    await userEvent.click(submitButton);

    expect(onSubmit).toHaveBeenCalledWith(
      EmployerApplicationRejectionReason.PAYMENT_ERROR
    );
  });

  it('shows hint to add internal note when OTHER reason is selected', async () => {
    render(
      <RejectEmployerApplicationDialog
        id="test-reject-dialog"
        isOpen
        onClose={jest.fn()}
        onSubmit={jest.fn()}
      />
    );

    expect(
      screen.queryByText('common:dialog.rejectEmployer.otherReasonHint')
    ).not.toBeInTheDocument();

    const otherRadio = screen.getByLabelText(
      `common:employerRejectionReasons.${EmployerApplicationRejectionReason.OTHER}`
    );
    await userEvent.click(otherRadio);

    expect(
      screen.getByText('common:dialog.rejectEmployer.otherReasonHint')
    ).toBeInTheDocument();
  });

  it('prevents dismissing the dialog via close button or Escape while loading', async () => {
    const onClose = jest.fn();

    render(
      <RejectEmployerApplicationDialog
        id="test-reject-dialog"
        isOpen
        isLoading
        onClose={onClose}
        onSubmit={jest.fn()}
      />
    );

    const closeButton = screen.getByRole('button', {
      name: /common:utility\.close/i,
    });
    await userEvent.click(closeButton);
    await userEvent.keyboard('{Escape}');

    expect(onClose).not.toHaveBeenCalled();
  });
});
