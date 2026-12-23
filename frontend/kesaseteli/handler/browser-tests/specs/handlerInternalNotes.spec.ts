import { createEmployerApplication } from '../common/data/employerApplicationFactories';
import { expect, handlerTest } from '../common/fixtures/handlerTestFixtures';
import { mockEmployerApplicationDetailBundle } from '../common/mocks/employerApplicationApiMocks';

handlerTest.describe('Handler internal notes', () => {
  handlerTest(
    'creates, edits, and deletes internal notes and keeps external messages disabled',
    async ({ page, employerApplicationDetailPage, notesAndTimeline }) => {
      const application = createEmployerApplication({
        id: 'employer-notes-1',
        status: 'application_handling' as ReturnType<
          typeof createEmployerApplication
        >['status'],
      });

      let capturedCreateIsImportant: boolean | undefined;
      let capturedUpdateContent: string | undefined;
      let deletedNoteId: string | undefined;

      await mockEmployerApplicationDetailBundle(page, {
        application,
        onNoteCreate: (payload) => {
          capturedCreateIsImportant = payload.is_important;
        },
        onNoteUpdate: (_noteId, payload) => {
          capturedUpdateContent = payload.content;
        },
        onNoteDelete: (noteId) => {
          deletedNoteId = noteId;
        },
      });

      await employerApplicationDetailPage.goto(application.id);
      await employerApplicationDetailPage.expectLoaded();

      // External message radio stays disabled when NEXT_PUBLIC_ENABLE_HANDLER_EXTERNAL_MESSAGES=false.
      await notesAndTimeline.expectExternalMessageOptionDisabled();

      const originalNoteContent =
        'Tarkistetaan palkkatosite ennen hyväksyntää.';
      await notesAndTimeline.createInternalNote({
        content: originalNoteContent,
        isImportant: true,
      });
      await expect.poll(() => capturedCreateIsImportant).toBe(true);
      await notesAndTimeline.expectNoteVisible(originalNoteContent);

      const updatedNoteContent = 'Palkkatosite tarkistettu ja kunnossa.';
      await notesAndTimeline.editNoteByContent(
        originalNoteContent,
        updatedNoteContent
      );
      await expect.poll(() => capturedUpdateContent).toBe(updatedNoteContent);
      await notesAndTimeline.expectNoteVisible(updatedNoteContent);

      await notesAndTimeline.deleteNoteByContent(updatedNoteContent);
      await expect.poll(() => deletedNoteId).toBe('created-note-1');
      await notesAndTimeline.expectNoteHidden(updatedNoteContent);
    }
  );
});
