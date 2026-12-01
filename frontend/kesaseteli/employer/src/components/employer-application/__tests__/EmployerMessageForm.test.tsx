import { screen, waitFor } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import renderComponent from 'kesaseteli-shared/__tests__/utils/components/render-component';
import React from 'react';

import EmployerMessageForm from '../EmployerMessageForm';

const mockMutate = jest.fn();

jest.mock('../../../hooks/backend/useSendMessageMutation', () => ({
  __esModule: true,
  default: () => ({ mutate: mockMutate, isPending: false }),
}));

describe('EmployerMessageForm', () => {
  beforeEach(() => {
    mockMutate.mockReset();
  });

  it('disables send button while the message is empty', () => {
    renderComponent(<EmployerMessageForm applicationId="app-1" />);
    expect(screen.getByRole('button', { name: /lähetä/i })).toBeDisabled();
  });

  it('sends message content and clears the form', async () => {
    mockMutate.mockImplementation((_payload, options) => options.onSuccess());
    renderComponent(<EmployerMessageForm applicationId="app-1" />);

    const input = screen.getByLabelText(/^viesti/i);
    await userEvent.type(input, 'Hei käsittelijä');
    await userEvent.click(screen.getByRole('button', { name: /lähetä/i }));

    expect(mockMutate).toHaveBeenCalledWith(
      { content: 'Hei käsittelijä' },
      expect.any(Object)
    );
    await waitFor(() => expect(input).toHaveValue(''));
  });
});
