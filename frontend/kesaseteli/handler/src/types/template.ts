/** Maps to the MessageTargetGroup enum values on the backend. */
export enum MessageTargetGroup {
  EMPLOYER = 'employer',
  YOUTH = 'youth',
}

export type MessageTemplate = {
  id: string;
  heading: string;
  text: string;
  target_group: string;
  language: string;
  created_at?: string;
  modified_at?: string;
};
