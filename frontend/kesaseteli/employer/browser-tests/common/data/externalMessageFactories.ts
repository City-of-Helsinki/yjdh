import {
  type HandlerNote,
  NoteTargetType,
  NoteType,
} from '../../../src/types/note';
import { getCurrentYear } from './employerApplicationFactories';

export const createExternalMessage = (
  overrides: Partial<HandlerNote> = {}
): HandlerNote => {
  const year = getCurrentYear();
  return {
    id: overrides.id ?? 'msg-1',
    content:
      overrides.content ??
      'Hei,\nVoisitteko toimittaa allekirjoitetun työsopimuksen?',
    author_username: overrides.author_username ?? 'kasittelija1',
    author_name: overrides.author_name ?? 'Kalle Käsittelijä',
    note_type: NoteType.EXTERNAL_MESSAGE,
    is_important: overrides.is_important ?? false,
    created_at: overrides.created_at ?? `${year}-06-21T12:15:00Z`,
    modified_at: overrides.modified_at ?? `${year}-06-21T12:15:00Z`,
    target_type: NoteTargetType.EMPLOYER_APPLICATION,
    target_id: overrides.target_id ?? 'app-1',
    seen_at: overrides.seen_at ?? null,
  };
};
