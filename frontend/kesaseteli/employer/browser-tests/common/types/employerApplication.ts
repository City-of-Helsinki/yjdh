import type Application from 'kesaseteli-shared/types/application';

export type MockEmployerApplicationRecord = Application & {
  created_at: string;
  modified_at?: string;
  is_separate_invoicer?: boolean;
  invoicer_name?: string;
  invoicer_email?: string;
  invoicer_phone_number?: string;
};
