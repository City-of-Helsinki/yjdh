import type { Page } from '@playwright/test';

import type {
  CreateNotePayload,
  HandlerNote,
  UpdateNotePayload,
} from '../../../src/types/note';
import type {
  TimelineItem,
  TimelineNoteItem,
} from '../../../src/types/timeline';
import { createTimelineNoteItem } from '../data/handlerNoteAndTimelineFactories';
import { DEFAULT_HANDLER_USER } from '../data/userAndDashboardFactories';
import {
  buildBackendUrlPattern,
  escapeRegExp,
  fulfillCorsJsonResponse,
  fulfillCorsPreflight,
  MOCKED_BACKEND_ORIGIN,
  parseJsonRequestBody,
  registerBackendJsonRoute,
} from './corsRouteHelper';

export type ApplicationApiKind = 'employerapplications' | 'youthapplications';

export type MockApplicationNotesAndTimelineOptions = {
  applicationApiKind: ApplicationApiKind;
  applicationId: string;
  initialTimelineItems?: TimelineItem[];
  onCreate?: (payload: CreateNotePayload) => void;
  onUpdate?: (noteId: string, payload: UpdateNotePayload) => void;
  onDelete?: (noteId: string) => void;
};

/**
 * Registers a unified stateful mock for `ApplicationTimeline` (`GET .../timeline/`),
 * `NoteForm` message templates (`GET /v1/templates/`),
 * and `NoteForm` / `NoteCard` mutations (`POST /v1/handlernotes/`, `PUT /v1/handlernotes/:id/`,
 * `DELETE /v1/handlernotes/:id/`).
 *
 * Detail pages render `<NotesSection>` without `showTimeline`, so all notes are read
 * via `GET .../timeline/` and invalidated on note mutations.
 */
export const mockApplicationNotesAndTimelineEndpoints = async (
  page: Page,
  {
    applicationApiKind,
    applicationId,
    initialTimelineItems = [],
    onCreate,
    onUpdate,
    onDelete,
  }: MockApplicationNotesAndTimelineOptions
): Promise<{ getTimelineItems: () => TimelineItem[] }> => {
  let timelineItems: TimelineItem[] = [...initialTimelineItems];
  let createdNoteCounter = 1;

  await registerBackendJsonRoute(page, {
    pathPattern: buildBackendUrlPattern('/v1/templates/'),
    method: 'GET',
    body: [],
  });

  const timelineUrlPattern = buildBackendUrlPattern(
    `/v1/${applicationApiKind}/${applicationId}/timeline/`
  );

  await page.route(timelineUrlPattern, async (route) => {
    if (route.request().method() === 'OPTIONS') {
      await fulfillCorsPreflight(route);
      return;
    }
    await fulfillCorsJsonResponse(route, {
      status: 200,
      body: timelineItems,
    });
  });

  const createNoteUrlPattern = buildBackendUrlPattern('/v1/handlernotes/');
  await page.route(createNoteUrlPattern, async (route) => {
    const request = route.request();
    if (request.method() === 'OPTIONS') {
      await fulfillCorsPreflight(route);
      return;
    }
    if (request.method() === 'GET') {
      const notesOnly = timelineItems.filter(
        (item): item is TimelineNoteItem => item.item_type === 'note'
      );
      await fulfillCorsJsonResponse(route, { status: 200, body: notesOnly });
      return;
    }
    if (request.method() !== 'POST') {
      await route.fallback();
      return;
    }

    const payload = parseJsonRequestBody<CreateNotePayload>(request);
    onCreate?.(payload);

    const newNoteId = `created-note-${createdNoteCounter}`;
    createdNoteCounter += 1;
    const createdItem = createTimelineNoteItem({
      id: newNoteId,
      content: payload.content,
      note_type: payload.note_type,
      is_important: payload.is_important,
      target_type: payload.target_type,
      target_id: payload.target_id,
      author_username: DEFAULT_HANDLER_USER.id,
      author_name: DEFAULT_HANDLER_USER.name,
    });
    timelineItems = [...timelineItems, createdItem];

    const createdNote: HandlerNote = {
      id: createdItem.id,
      content: createdItem.content,
      author_username: createdItem.author_username,
      author_name: createdItem.author_name,
      note_type: createdItem.note_type,
      is_important: createdItem.is_important,
      created_at: createdItem.created_at,
      modified_at: createdItem.modified_at,
      target_type: createdItem.target_type,
      target_id: createdItem.target_id,
      seen_at: createdItem.seen_at,
    };

    await fulfillCorsJsonResponse(route, { status: 201, body: createdNote });
  });

  const noteDetailUrlPattern = new RegExp(
    `^${escapeRegExp(MOCKED_BACKEND_ORIGIN)}/v1/handlernotes/([^/]+)/$`
  );

  await page.route(noteDetailUrlPattern, async (route) => {
    const request = route.request();
    if (request.method() === 'OPTIONS') {
      await fulfillCorsPreflight(route);
      return;
    }

    const match = noteDetailUrlPattern.exec(request.url());
    const noteId = match?.[1] ?? '';

    if (request.method() === 'PUT') {
      const payload = parseJsonRequestBody<UpdateNotePayload>(request);
      onUpdate?.(noteId, payload);

      const nowIso = new Date().toISOString();
      let updatedNote: TimelineNoteItem | undefined;
      timelineItems = timelineItems.map((item) => {
        if (item.item_type === 'note' && item.id === noteId) {
          updatedNote = {
            ...item,
            content: payload.content,
            note_type: payload.note_type,
            is_important: payload.is_important,
            modified_at: nowIso,
          };
          return updatedNote;
        }
        return item;
      });

      await fulfillCorsJsonResponse(route, {
        status: updatedNote ? 200 : 404,
        body: updatedNote ?? { detail: 'Not found.' },
      });
      return;
    }

    if (request.method() === 'DELETE') {
      onDelete?.(noteId);
      timelineItems = timelineItems.filter(
        (item) => !(item.item_type === 'note' && item.id === noteId)
      );
      await fulfillCorsJsonResponse(route, { status: 204 });
      return;
    }

    await route.fallback();
  });

  return {
    getTimelineItems: () => timelineItems,
  };
};
