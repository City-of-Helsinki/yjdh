import type { HandlerNote } from '../../../src/types/note';
import type {
  ActivityLogItem,
  TimelineNoteItem,
} from '../../../src/types/timeline';
import { DEFAULT_HANDLER_USER } from './userAndDashboardFactories';

export const createHandlerNote = (
  overrides: Partial<HandlerNote> = {}
): HandlerNote => {
  const nowIso = new Date().toISOString();
  return {
    id: 'note-1',
    content: 'Alustava sisäinen huomio',
    author_username: DEFAULT_HANDLER_USER.id,
    author_name: DEFAULT_HANDLER_USER.name,
    note_type: 'internal' as HandlerNote['note_type'],
    is_important: false,
    created_at: nowIso,
    modified_at: nowIso,
    target_type: 'employerapplication' as HandlerNote['target_type'],
    target_id: 'employer-app-1',
    seen_at: null,
    ...overrides,
  };
};

export const createTimelineNoteItem = (
  noteOverrides: Partial<HandlerNote> = {}
): TimelineNoteItem => ({
  ...createHandlerNote(noteOverrides),
  item_type: 'note' as TimelineNoteItem['item_type'],
});

export const createTimelineActivityItem = (
  overrides: Partial<ActivityLogItem> = {}
): ActivityLogItem => ({
  item_type: 'activity' as ActivityLogItem['item_type'],
  action_type: 'application_received' as ActivityLogItem['action_type'],
  old_value: '',
  new_value: '',
  author_name: DEFAULT_HANDLER_USER.name,
  created_at: new Date().toISOString(),
  target_id: 'employer-app-1',
  target_type: 'employerapplication',
  ...overrides,
});
