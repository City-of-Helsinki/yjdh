import { type Locator, expect } from '@playwright/test';

import { getEmployerFinnishText } from '../translations/employerFinnishText';
import { BasePageModel } from './BasePageModel';

export class ConfirmDialogModel extends BasePageModel {
  get dialog(): Locator {
    return this.page.getByRole('dialog');
  }

  async expectOpen(): Promise<void> {
    await expect(this.dialog).toBeVisible();
  }

  async expectClosed(): Promise<void> {
    await expect(this.dialog).toBeHidden();
  }

  async confirmDiscard(): Promise<void> {
    await this.dialog
      .getByRole('button', {
        name: getEmployerFinnishText('application.buttons.discard'),
      })
      .click();
  }

  async confirmDelete(): Promise<void> {
    await this.dialog
      .getByRole('button', {
        name: getEmployerFinnishText('application.buttons.delete'),
      })
      .click();
  }

  async cancel(): Promise<void> {
    await this.dialog
      .getByRole('button', {
        name: getEmployerFinnishText('dialog.cancel'),
      })
      .click();
  }
}
