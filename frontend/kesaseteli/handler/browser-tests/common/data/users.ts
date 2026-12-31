import type { MockOidcUserinfo } from '../types/user';

export const DEFAULT_HANDLER_USER: MockOidcUserinfo = {
  id: 'handler-user-1',
  name: 'Käsittelijä Käyttäjä',
  given_name: 'Käsittelijä',
  family_name: 'Käyttäjä',
  email: 'kasittelija@example.hel.fi',
  is_staff: true,
};

export const DEFAULT_APPROVER_USER: MockOidcUserinfo = {
  id: 'approver-user-1',
  name: 'Hyväksyjä Käyttäjä',
  given_name: 'Hyväksyjä',
  family_name: 'Käyttäjä',
  email: 'hyvaksyja@example.hel.fi',
  is_staff: true,
};

export const OTHER_HANDLER_USER: MockOidcUserinfo = {
  id: 'handler-user-2',
  name: 'Toinen Käsittelijä',
  given_name: 'Toinen',
  family_name: 'Käsittelijä',
  email: 'toinen.kasittelija@example.hel.fi',
  is_staff: true,
};
