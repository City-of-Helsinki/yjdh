import { useRouter } from 'next/router';
import * as React from 'react';
import { clearQueryParams } from 'shared/utils/query.utils';

const useClearQueryParams = (): void => {
  const { isReady } = useRouter();

  React.useEffect(() => {
    if (isReady) {
      clearQueryParams();
    }
  }, [isReady]);
};

export default useClearQueryParams;
