import { type Locator, type Page, expect } from '@playwright/test';

import { getHandlerFinnishText } from '../translations/handlerFinnishText';
import { BasePageModel } from './BasePageModel';

export class ApplicationNotesAndTimelineModel extends BasePageModel {
  public readonly noteForm: Locator;

  public readonly instructionsHeading: Locator;

  public readonly noteContentTextarea: Locator;

  public readonly isImportantCheckbox: Locator;

  public readonly internalNoteRadio: Locator;

  public readonly externalMessageRadio: Locator;

  public readonly addNoteButton: Locator;

  public readonly timelineList: Locator;

  public readonly deleteNoteDialog: Locator;

  public constructor(page: Page) {
    super(page);
    this.noteForm = this.mainLandmark.getByRole('form', {
      name: getHandlerFinnishText('handlerNotes.addNote'),
    });
    this.instructionsHeading = this.noteForm.getByRole('heading', {
      level: 3,
      name: getHandlerFinnishText('handlerNotes.instructions.label'),
    });
    this.noteContentTextarea = this.noteForm.getByRole('textbox', {
      name: getHandlerFinnishText('handlerNotes.notePlaceholder'),
    });
    this.isImportantCheckbox = this.noteForm.getByRole('checkbox', {
      name: getHandlerFinnishText('handlerNotes.isImportantLabel'),
    });
    this.internalNoteRadio = this.noteForm.getByRole('radio', {
      name: getHandlerFinnishText('handlerNotes.noteType.internal'),
    });
    this.externalMessageRadio = this.noteForm.getByRole('radio', {
      name: getHandlerFinnishText('handlerNotes.noteType.external_message'),
    });
    this.addNoteButton = this.noteForm.getByRole('button', {
      name: getHandlerFinnishText('handlerNotes.addNote'),
      exact: true,
    });
    this.timelineList = this.mainLandmark.getByRole('list');
    this.deleteNoteDialog = page.getByRole('dialog', {
      name: getHandlerFinnishText('handlerNotes.deleteConfirmTitle'),
    });
  }

  public getNoteListItem(noteContent: string): Locator {
    return this.timelineList
      .getByRole('listitem')
      .filter({ hasText: noteContent });
  }

  public async createInternalNote({
    content,
    isImportant = false,
  }: {
    content: string;
    isImportant?: boolean;
  }): Promise<void> {
    await this.noteContentTextarea.fill(content);
    if (isImportant) {
      await this.isImportantCheckbox.check();
    }
    await this.addNoteButton.click();
  }

  public async editNoteByContent(
    currentContent: string,
    newContent: string
  ): Promise<void> {
    const noteItem = this.getNoteListItem(currentContent);
    const editLabel = getHandlerFinnishText('handlerNotes.editNote');
    const saveNoteLabel = getHandlerFinnishText('handlerNotes.saveNote');
    // Both the action button and the inline edit textarea use the accessible name "Muokkaa".
    await noteItem
      .getByRole('button', { name: editLabel, exact: true })
      .click();
    // Target the active edit form directly because once the textarea value changes,
    // filtering the listitem by `currentContent` no longer matches.
    const editForm = this.timelineList.getByRole('form', {
      name: saveNoteLabel,
    });
    await editForm.getByRole('textbox', { name: editLabel }).fill(newContent);
    await editForm
      .getByRole('button', {
        name: saveNoteLabel,
        exact: true,
      })
      .click();
  }

  public async deleteNoteByContent(noteContent: string): Promise<void> {
    const noteItem = this.getNoteListItem(noteContent);
    const deleteLabel = getHandlerFinnishText('handlerNotes.deleteNote');
    await noteItem
      .getByRole('button', { name: deleteLabel, exact: true })
      .click();
    await expect(this.deleteNoteDialog).toBeVisible();
    await this.deleteNoteDialog
      .getByRole('button', {
        name: getHandlerFinnishText('handlerNotes.deleteConfirmButton'),
        exact: true,
      })
      .click();
  }

  public async expectNoteVisible(content: string): Promise<void> {
    await expect(this.getNoteListItem(content)).toBeVisible();
  }

  public async expectNoteHidden(content: string): Promise<void> {
    await expect(this.getNoteListItem(content)).toHaveCount(0);
  }

  public async expectExternalMessageOptionDisabled(): Promise<void> {
    await expect(this.externalMessageRadio).toBeDisabled();
  }
}
