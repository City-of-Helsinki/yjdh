import { renderHook } from '@testing-library/react';
import useClearQueryParams from 'kesaseteli/employer/hooks/useClearQueryParams';
import { useRouter } from 'next/router';
import { clearQueryParams } from 'shared/utils/query.utils';

jest.mock('next/router', () => ({
  useRouter: jest.fn(),
}));

jest.mock('shared/utils/query.utils', () => ({
  clearQueryParams: jest.fn(),
}));

describe('useClearQueryParams', () => {
  const mockUseRouter = useRouter as jest.Mock;
  const mockClearQueryParams = clearQueryParams as jest.Mock;

  beforeEach(() => {
    jest.clearAllMocks();
  });

  it('does not clear query params while the router is not ready', () => {
    mockUseRouter.mockReturnValue({ isReady: false });

    renderHook(() => useClearQueryParams());

    expect(mockClearQueryParams).not.toHaveBeenCalled();
  });

  it('clears query params once when the router becomes ready', () => {
    mockUseRouter.mockReturnValue({ isReady: false });

    const { rerender } = renderHook(() => useClearQueryParams());
    expect(mockClearQueryParams).not.toHaveBeenCalled();

    mockUseRouter.mockReturnValue({ isReady: true });
    rerender();
    expect(mockClearQueryParams).toHaveBeenCalledTimes(1);

    rerender();
    expect(mockClearQueryParams).toHaveBeenCalledTimes(1);
  });

  it('clears query params immediately if the router is already ready', () => {
    mockUseRouter.mockReturnValue({ isReady: true });

    const { rerender } = renderHook(() => useClearQueryParams());
    expect(mockClearQueryParams).toHaveBeenCalledTimes(1);

    rerender();
    expect(mockClearQueryParams).toHaveBeenCalledTimes(1);
  });
});
