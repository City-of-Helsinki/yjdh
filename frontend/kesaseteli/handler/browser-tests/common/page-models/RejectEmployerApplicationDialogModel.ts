import { type Locator, type Page, expect } from '@playwright/test';

import { getHandlerFinnishText } from '../translations/handlerFinnishText';

export class RejectEmployerApplicationDialogModel {
  public readonly dialog: Locator;

  public readonly dialogHeading: Locator;

  public readonly otherReasonHintNotice: Locator;

  public readonly cancelButton: Locator;

  public readonly closeButton: Locator;

  public constructor(page: Page) {
    this.dialog = page.getByRole('dialog');
    this.dialogHeading = this.dialog.getByRole('heading');
    this.otherReasonHintNotice = this.dialog.getByText(
      getHandlerFinnishText('dialog.rejectEmployer.otherReasonHint')
    );
    this.cancelButton = this.dialog.getByRole('button', {
      name: getHandlerFinnishText('dialog.cancel'),
      exact: true,
    });
    this.closeButton = this.dialog.getByRole('button', {
      name: getHandlerFinnishText('utility.close'),
      exact: true,
    });
  }

  public getSubmitButton(
    submitLabel: string = getHandlerFinnishText('dialog.reject.submit')
  ): Locator {
    return this.dialog.getByRole('button', {
      name: submitLabel,
      exact: true,
    });
  }

  public async expectOpen(expectedTitle?: string): Promise<void> {
    await expect(this.dialog).toBeVisible();
    if (expectedTitle) {
      await expect(this.dialogHeading).toHaveText(expectedTitle);
    }
  }

  public async expectSubmitDisabled(submitLabel?: string): Promise<void> {
    await expect(this.getSubmitButton(submitLabel)).toBeDisabled();
  }

  public async selectRejectionReason(reasonLabel: string): Promise<void> {
    await this.dialog.getByText(reasonLabel, { exact: true }).click();
    await expect(
      this.dialog.getByRole('radio', { name: reasonLabel, exact: true })
    ).toBeChecked();
  }

  public async expectOtherReasonHintVisible(): Promise<void> {
    await expect(this.otherReasonHintNotice).toBeVisible();
  }

  public async confirmRejection(submitLabel?: string): Promise<void> {
    await this.getSubmitButton(submitLabel).click();
  }

  public async cancel(): Promise<void> {
    await this.cancelButton.click();
  }
}
