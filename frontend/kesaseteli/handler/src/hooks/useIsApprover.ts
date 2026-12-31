import useCurrentUserQuery from 'kesaseteli/handler/hooks/backend/useCurrentUserQuery';
import useUserQuery from 'kesaseteli/handler/hooks/backend/useUserQuery';
import { ROUTES_FOR_ANONYMOUS_USERS } from 'kesaseteli-shared/constants/routes';
import { useRouter } from 'next/router';
import React from 'react';

type UseIsApproverResult = {
  isApprover: boolean;
  isLoading: boolean;
};

/**
 * Hook to determine whether the current user has the approver role.
 *
 * Automatically resolves authentication state from `useUserQuery` and
 * derives the approver role from the backend `currentUserQuery` response.
 *
 * @returns Object containing isApprover and isLoading flags.
 */
const useIsApprover = (): UseIsApproverResult => {
  const router = useRouter();

  const skipAuthCheck = React.useMemo(
    () => ROUTES_FOR_ANONYMOUS_USERS.includes(router?.route ?? ''),
    [router?.route]
  );

  const { data: user, isSuccess } = useUserQuery({
    enabled: !skipAuthCheck,
  });

  const isAuthenticated = isSuccess && Boolean(user);

  const currentUserQuery = useCurrentUserQuery({
    enabled: isAuthenticated,
  });

  return React.useMemo(() => {
    let isApprover = false;
    let isLoading = false;

    if (!isAuthenticated) {
      isApprover = false;
    } else {
      isApprover = currentUserQuery.data?.is_approver ?? false;
      isLoading = currentUserQuery.isLoading;
    }

    return {
      isApprover,
      isLoading,
    };
  }, [
    isAuthenticated,
    currentUserQuery.data?.is_approver,
    currentUserQuery.isLoading,
  ]);
};

export default useIsApprover;
