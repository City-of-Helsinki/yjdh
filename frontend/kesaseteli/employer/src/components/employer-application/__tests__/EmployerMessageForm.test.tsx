import { screen } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import renderComponent from 'kesaseteli-shared/__tests__/utils/components/render-component';
import React from 'react';

import EmployerMessageForm from '../EmployerMessageForm';

const mockOnDraftChange = jest.fn();
const mockOnSubmit = jest.fn();

describe('EmployerMessageForm', () => {
  beforeEach(() => {
    mockOnDraftChange.mockReset();
    mockOnSubmit.mockReset();
  });

  it('disables send button while the message is empty', () => {
    renderComponent(
      <EmployerMessageForm
        draft=""
        onDraftChange={mockOnDraftChange}
        isPending={false}
        onSubmit={mockOnSubmit}
      />
    );
    expect(screen.getByRole('button', { name: /lähet/i })).toBeDisabled();
  });

  it('submits the current draft', async () => {
    renderComponent(
      <EmployerMessageForm
        draft="Hei käsittelijä"
        onDraftChange={mockOnDraftChange}
        isPending={false}
        onSubmit={mockOnSubmit}
      />
    );

    await userEvent.click(screen.getByRole('button', { name: /lähetä/i }));

    expect(mockOnSubmit).toHaveBeenCalledWith('Hei käsittelijä');
  });

  it('keeps the message editable while sending', () => {
    renderComponent(
      <EmployerMessageForm
        draft="Hei käsittelijä"
        onDraftChange={mockOnDraftChange}
        isPending
        onSubmit={mockOnSubmit}
      />
    );

    expect(screen.getByRole('button', { name: /lähet/i })).toBeDisabled();
    expect(screen.getByLabelText(/^viesti/i)).toBeEnabled();
  });
});
