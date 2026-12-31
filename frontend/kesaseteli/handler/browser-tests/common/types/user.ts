export type MockOidcUserinfo = {
  id: string;
  name: string;
  given_name: string;
  family_name: string;
  email: string;
  is_staff: boolean;
};

export type MockCurrentUserProfile = {
  id: string;
  username: string;
  name: string;
  email: string;
  is_staff: boolean;
  is_approver: boolean;
};
