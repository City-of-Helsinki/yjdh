import { fireEvent, render, screen } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import { AxiosError, AxiosHeaders } from 'axios';
import ConfirmPage, { getStaticProps } from 'kesaseteli/youth/pages/confirm';
import renderComponent from 'kesaseteli-shared/__tests__/utils/components/render-component';
import React from 'react';
import theme from 'shared/styles/theme';
import { ThemeProvider } from 'styled-components';

const mockGoToPage = jest.fn();
const mockVerificationError = jest.fn();
const mockRequestCode = {
  isPending: false,
  isSuccess: false,
  mutate: jest.fn(),
};
const mockVerifyCode = {
  isPending: false,
  isSuccess: false,
  mutate: jest.fn(),
};
const mockUseRequestCode = jest.fn((applicationId: string) => {
  void applicationId;
  return mockRequestCode;
});
const mockUseVerifyCode = jest.fn((applicationId: string) => {
  void applicationId;
  return mockVerifyCode;
});
const mockRouterQueryParam: {
  isRouterLoading: boolean;
  value?: string;
} = {
  isRouterLoading: false,
  value: 'application-123',
};
const mockUseRouterQueryParam = jest.fn((queryParam: string) => {
  void queryParam;
  return mockRouterQueryParam;
});

jest.mock('next-i18next', () => ({
  useTranslation: () => ({
    i18n: { language: 'fi' },
    t: (key: string) =>
      ({
        'common:appName': 'Summer Job Voucher',
        'common:verification.code': 'Verification code',
        'common:verification.codeError':
          'The verification code must contain six digits',
        'common:verification.emailSent': 'Verification code sent',
        'common:verification.invalidOrExpiredCode':
          'The verification code is invalid or expired',
        'common:verification.missingApplicationId': 'Application ID is missing',
        'common:verification.resendCode': 'Send a new verification code',
        'common:verification.sendCode': 'Send code',
        'common:verification.title': 'Confirm identity',
        'common:verification.verify': 'Verify',
      }[key] ?? key),
  }),
}));

jest.mock('shared/hooks/useGoToPage', () => ({
  __esModule: true,
  default: () => mockGoToPage,
}));

jest.mock('shared/hooks/useRouterQueryParam', () => ({
  __esModule: true,
  default: (queryParam: string) => {
    mockUseRouterQueryParam(queryParam);
    return mockRouterQueryParam;
  },
}));

jest.mock('shared/hooks/useErrorHandler', () => ({
  __esModule: true,
  default: () => mockVerificationError,
}));

jest.mock(
  'kesaseteli/youth/hooks/backend/useRequestAdditionalInfoVerificationQuery',
  () => ({
    __esModule: true,
    default: (applicationId: string) => {
      mockUseRequestCode(applicationId);
      return mockRequestCode;
    },
  })
);

jest.mock(
  'kesaseteli/youth/hooks/backend/useVerifyAdditionalInfoQuery',
  () => ({
    __esModule: true,
    default: (applicationId: string) => {
      mockUseVerifyCode(applicationId);
      return mockVerifyCode;
    },
  })
);

describe('frontend/kesaseteli/youth/src/pages/confirm.tsx', () => {
  beforeEach(() => {
    mockGoToPage.mockReset();
    mockVerificationError.mockReset();
    mockRequestCode.isPending = false;
    mockRequestCode.isSuccess = false;
    mockRequestCode.mutate.mockReset();
    mockVerifyCode.isPending = false;
    mockVerifyCode.isSuccess = false;
    mockVerifyCode.mutate.mockReset();
    mockUseRequestCode.mockClear();
    mockUseVerifyCode.mockClear();
    mockUseRouterQueryParam.mockClear();
    mockRouterQueryParam.isRouterLoading = false;
    mockRouterQueryParam.value = 'application-123';
  });

  it('exports static translation props', () => {
    expect(getStaticProps).toEqual(expect.any(Function));
  });

  it('shows a loading spinner while the router is loading', () => {
    mockRouterQueryParam.isRouterLoading = true;

    renderComponent(<ConfirmPage />);

    expect(mockUseRouterQueryParam).toHaveBeenCalledWith('id');
    expect(mockUseRequestCode).toHaveBeenCalledWith('application-123');
    expect(mockUseVerifyCode).toHaveBeenCalledWith('application-123');
    expect(screen.getByTestId('page-loading-spinner')).toBeInTheDocument();
  });

  it('shows an alert when the application id is missing', () => {
    mockRouterQueryParam.value = undefined;

    renderComponent(<ConfirmPage />);

    expect(mockUseRequestCode).toHaveBeenCalledWith('');
    expect(mockUseVerifyCode).toHaveBeenCalledWith('');
    expect(
      screen.getByRole('region', { name: 'Notification' })
    ).toHaveTextContent('Application ID is missing');
    expect(
      screen.queryByRole('heading', { name: 'Confirm identity' })
    ).not.toBeInTheDocument();
    expect(screen.getByTestId('confirm-identity')).toHaveTextContent(
      'Application ID is missing'
    );
  });

  it('renders the confirmation container when the application id exists', () => {
    renderComponent(<ConfirmPage />);

    expect(screen.getByTestId('confirm-identity')).toBeInTheDocument();
    expect(
      screen.getByRole('heading', { name: 'Confirm identity' })
    ).toBeInTheDocument();
  });

  it('passes the application id to both verification queries', () => {
    renderComponent(<ConfirmPage />);

    expect(mockUseRequestCode).toHaveBeenCalledWith('application-123');
    expect(mockUseVerifyCode).toHaveBeenCalledWith('application-123');
  });

  it('shows the loading state while requesting a verification code', () => {
    mockRequestCode.isPending = true;

    renderComponent(<ConfirmPage />);

    expect(screen.getByRole('button', { name: 'loading' })).toBeDisabled();
  });

  it('requests a verification code when the send button is clicked', async () => {
    renderComponent(<ConfirmPage />);

    await userEvent.click(screen.getByRole('button', { name: 'Send code' }));

    expect(mockRequestCode.mutate).toHaveBeenCalledTimes(1);
  });

  it('keeps the code-entry form visible when a resend fails and resets on applicationId change', async () => {
    mockRequestCode.mutate.mockImplementationOnce((_data, options) => {
      mockRequestCode.isSuccess = true;
      options?.onSuccess?.();
    });

    const { rerender } = render(<ConfirmPage />, {
      wrapper: ({ children }) => (
        <ThemeProvider theme={theme}>{children}</ThemeProvider>
      ),
    });

    await userEvent.click(screen.getByRole('button', { name: 'Send code' }));
    rerender(<ConfirmPage />);

    expect(
      screen.getByRole('textbox', { name: /Verification code/ })
    ).toBeInTheDocument();

    mockRequestCode.mutate.mockImplementationOnce(() => {
      mockRequestCode.isSuccess = false;
    });
    await userEvent.click(
      screen.getByRole('button', { name: 'Send a new verification code' })
    );
    rerender(<ConfirmPage />);

    expect(
      screen.getByRole('textbox', { name: /Verification code/ })
    ).toBeInTheDocument();

    mockRouterQueryParam.value = 'application-456';
    rerender(<ConfirmPage />);

    expect(
      screen.queryByRole('textbox', { name: /Verification code/ })
    ).not.toBeInTheDocument();
    expect(
      screen.getByRole('button', { name: 'Send code' })
    ).toBeInTheDocument();
  });

  it('renders the verification form after a code has been sent', () => {
    mockRequestCode.isSuccess = true;

    renderComponent(<ConfirmPage />);

    expect(screen.getByText('Verification code sent')).toBeInTheDocument();
    expect(
      screen.getByRole('textbox', { name: /Verification code/ })
    ).toBeInTheDocument();
    expect(screen.getByRole('button', { name: 'Verify' })).toBeInTheDocument();
    expect(
      screen.getByRole('button', { name: 'Send a new verification code' })
    ).toBeInTheDocument();
  });

  it('resends a verification code from the code-entry form', async () => {
    mockRequestCode.isSuccess = true;

    renderComponent(<ConfirmPage />);

    await userEvent.click(
      screen.getByRole('button', { name: 'Send a new verification code' })
    );

    expect(mockRequestCode.mutate).toHaveBeenCalledTimes(1);
  });

  it('disables resend while a verification code request is pending', () => {
    mockRequestCode.isSuccess = true;
    mockRequestCode.isPending = true;

    renderComponent(<ConfirmPage />);

    expect(screen.getByRole('button', { name: 'loading' })).toBeDisabled();
  });

  it('does not verify an empty or malformed code', async () => {
    mockRequestCode.isSuccess = true;

    renderComponent(<ConfirmPage />);
    const input = screen.getByRole('textbox', { name: /Verification code/ });
    const verifyButton = screen.getByRole('button', { name: 'Verify' });

    await userEvent.click(verifyButton);
    expect(mockVerifyCode.mutate).not.toHaveBeenCalled();
    expect(
      await screen.findByText('The verification code must contain six digits')
    ).toBeInTheDocument();

    await userEvent.type(input, '12345');
    await userEvent.click(verifyButton);

    expect(mockVerifyCode.mutate).not.toHaveBeenCalled();
    expect(
      await screen.findByText('The verification code must contain six digits')
    ).toBeInTheDocument();
  });

  it('verifies a valid code and redirects using useGoToPage', async () => {
    mockRequestCode.isSuccess = true;
    mockVerifyCode.mutate.mockImplementation((_data, options) => {
      options?.onSuccess?.();
    });

    renderComponent(<ConfirmPage />);
    await userEvent.type(
      screen.getByRole('textbox', { name: /Verification code/ }),
      '123456'
    );
    await userEvent.click(screen.getByRole('button', { name: 'Verify' }));

    expect(mockVerifyCode.mutate).toHaveBeenCalledWith(
      { code: '123456' },
      expect.objectContaining({ onSuccess: expect.any(Function) })
    );
    expect(mockVerifyCode.mutate).toHaveBeenCalledTimes(1);
    expect(mockGoToPage).toHaveBeenCalledWith(
      '/additional_info?id=application-123'
    );
  });

  it('submits the verification form when Enter is pressed in the code field', async () => {
    mockRequestCode.isSuccess = true;
    mockVerifyCode.mutate.mockImplementation((_data, options) => {
      options?.onSuccess?.();
    });

    renderComponent(<ConfirmPage />);
    await userEvent.type(
      screen.getByRole('textbox', { name: /Verification code/ }),
      '123456{Enter}'
    );

    expect(mockVerifyCode.mutate).toHaveBeenCalledWith(
      { code: '123456' },
      expect.objectContaining({ onSuccess: expect.any(Function) })
    );
    expect(mockVerifyCode.mutate).toHaveBeenCalledTimes(1);
    expect(mockGoToPage).toHaveBeenCalledWith(
      '/additional_info?id=application-123'
    );
  });

  it('shows an inline error when verification returns HTTP 400', async () => {
    mockRequestCode.isSuccess = true;
    const error = new AxiosError(
      'Request failed with status code 400',
      'ERR_BAD_REQUEST',
      undefined,
      undefined,
      {
        status: 400,
        statusText: 'Bad Request',
        headers: {},
        config: { headers: new AxiosHeaders() },
        data: { detail: 'The verification code is invalid or expired.' },
      }
    );
    mockVerifyCode.mutate.mockImplementation((_data, options) => {
      options?.onError?.(error);
    });

    renderComponent(<ConfirmPage />);
    await userEvent.type(
      screen.getByRole('textbox', { name: /Verification code/ }),
      '123456'
    );
    await userEvent.click(screen.getByRole('button', { name: 'Verify' }));

    expect(
      await screen.findByText('The verification code is invalid or expired')
    ).toBeInTheDocument();
    expect(mockVerificationError).not.toHaveBeenCalled();

    await userEvent.click(
      screen.getByRole('button', { name: 'Send a new verification code' })
    );
    expect(mockRequestCode.mutate).toHaveBeenCalledTimes(1);
  });

  it('handles a non-400 verification failure once from the form mutation callback', async () => {
    mockRequestCode.isSuccess = true;
    const error = new Error('verification failed');
    mockVerifyCode.mutate.mockImplementation((_data, options) => {
      options?.onError?.(error);
    });

    renderComponent(<ConfirmPage />);
    await userEvent.type(
      screen.getByRole('textbox', { name: /Verification code/ }),
      '123456'
    );
    await userEvent.click(screen.getByRole('button', { name: 'Verify' }));

    expect(mockVerificationError).toHaveBeenCalledTimes(1);
    expect(mockVerificationError).toHaveBeenCalledWith(error);
  });

  it('URL-encodes the application id when redirecting', async () => {
    mockRequestCode.isSuccess = true;
    mockRouterQueryParam.value = 'app/with spaces';
    mockVerifyCode.mutate.mockImplementation((_data, options) => {
      options?.onSuccess?.();
    });

    renderComponent(<ConfirmPage />);
    await userEvent.type(
      screen.getByRole('textbox', { name: /Verification code/ }),
      '123456'
    );
    await userEvent.click(screen.getByRole('button', { name: 'Verify' }));

    expect(mockGoToPage).toHaveBeenCalledWith(
      '/additional_info?id=app%2Fwith%20spaces'
    );
  });

  it('uses inputMode="numeric" on the verification code field', () => {
    mockRequestCode.isSuccess = true;

    renderComponent(<ConfirmPage />);
    const input = screen.getByRole('textbox', { name: /Verification code/ });

    expect(input).toHaveAttribute('inputmode', 'numeric');
    fireEvent.change(input, { target: { value: '123456' } });

    expect(input).toHaveValue('123456');
  });
});
