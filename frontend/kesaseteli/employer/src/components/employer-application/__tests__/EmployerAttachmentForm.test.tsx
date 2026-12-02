import { screen } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import renderComponent from 'kesaseteli-shared/__tests__/utils/components/render-component';
import React from 'react';

import EmployerAttachmentForm from '../EmployerAttachmentForm';

const mockMutate = jest.fn();

jest.mock('../../../hooks/backend/useOpenAttachment', () => ({
  __esModule: true,
  default: () => jest.fn(),
}));

jest.mock(
  '../../../hooks/backend/useUploadAdditionalAttachmentMutation',
  () => ({
    __esModule: true,
    default: () => ({ mutate: mockMutate, isPending: false }),
  })
);

describe('EmployerAttachmentForm', () => {
  beforeEach(() => {
    mockMutate.mockReset();
  });

  it('uploads the file with the default type', async () => {
    renderComponent(
      <EmployerAttachmentForm
        voucherId="v-1"
        applicationId="a-1"
        attachments={[]}
      />
    );
    const file = new File(['pdf'], 'liite.pdf', { type: 'application/pdf' });
    await userEvent.upload(
      screen.getByTestId('employer-attachment-file-input'),
      file
    );
    expect(mockMutate).toHaveBeenCalledWith(
      { file, attachmentType: 'employment_contract' },
      expect.any(Object)
    );
  });

  it('uploads the file with the selected type', async () => {
    renderComponent(
      <EmployerAttachmentForm
        voucherId="v-1"
        applicationId="a-1"
        attachments={[]}
      />
    );
    await userEvent.click(screen.getByLabelText('Palkkalaskelma'));
    const file = new File(['pdf'], 'liite.pdf', { type: 'application/pdf' });
    await userEvent.upload(
      screen.getByTestId('employer-attachment-file-input'),
      file
    );
    expect(mockMutate).toHaveBeenCalledWith(
      { file, attachmentType: 'payslip' },
      expect.any(Object)
    );
  });

  it('does not upload files of unsupported type', async () => {
    renderComponent(
      <EmployerAttachmentForm
        voucherId="v-1"
        applicationId="a-1"
        attachments={[]}
      />
    );
    const file = new File(['txt'], 'a.txt', { type: 'text/plain' });
    await userEvent.upload(
      screen.getByTestId('employer-attachment-file-input'),
      file,
      { applyAccept: false }
    );
    expect(mockMutate).not.toHaveBeenCalled();
  });

  it('lists uploaded attachments', () => {
    renderComponent(
      <EmployerAttachmentForm
        voucherId="v-1"
        applicationId="a-1"
        attachments={[
          {
            id: 'x',
            summer_voucher: 'v-1',
            application: 'a-1',
            attachment_file_name: 'sopimus.pdf',
            attachment_type: 'employment_contract',
            content_type: 'application/pdf',
          },
        ]}
      />
    );
    expect(screen.getByText('sopimus.pdf')).toBeInTheDocument();
  });
});
