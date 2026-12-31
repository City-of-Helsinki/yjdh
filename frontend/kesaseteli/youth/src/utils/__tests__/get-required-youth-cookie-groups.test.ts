import getRequiredYouthCookieGroups from '../get-required-youth-cookie-groups';

describe('getRequiredYouthCookieGroups', () => {
  it('includes the sessionid cookie in the essential group', () => {
    const groups = getRequiredYouthCookieGroups();
    const essentialGroup = groups.find(
      (group) => group.groupId === 'essential'
    );

    expect(essentialGroup).toBeDefined();
    expect(essentialGroup?.cookies.map((cookie) => cookie.name)).toContain(
      'sessionid'
    );
  });
});
