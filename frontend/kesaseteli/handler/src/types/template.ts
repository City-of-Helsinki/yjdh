/** Maps to the MessageTargetGroup enum values on the backend. */
export enum MessageTargetGroup {
  EMPLOYER = 'employer',
  YOUTH = 'youth',
}

/**
 * Tag identifying informational / closing message templates (such as
 * "Kiitos toimittamistanne tiedoista") that must NOT automatically check
 * "Move application to 'Additional information requested'" in NoteForm.
 */
export const THANK_YOU_TEMPLATE_TAG = 'thank_you';

export type MessageTemplate = {
  id: string;
  /**
   * Non-unique identifier that couples equivalent templates across languages,
   * links seeded templates back to templates.json, and flags closing templates
   * matching `THANK_YOU_TEMPLATE_TAG`.
   */
  tag: string;
  heading: string;
  text: string;
  target_group: string;
  language: string;
  created_at?: string;
  modified_at?: string;
};
