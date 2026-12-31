import getRequiredCookieGroups from 'kesaseteli-shared/utils/getRequiredCookieGroups';
import type { RequiredGroups } from 'shared/utils/cookieConsentSettings';

const getRequiredYouthCookieGroups = (): RequiredGroups =>
  getRequiredCookieGroups({
    includeSessionIdCookie: true, // Needed for youth additional info PIN verification session
  });

export default getRequiredYouthCookieGroups;
