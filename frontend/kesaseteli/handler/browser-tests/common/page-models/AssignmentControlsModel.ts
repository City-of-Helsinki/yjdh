import { type Locator, type Page, expect } from '@playwright/test';

import { getHandlerFinnishText } from '../translations/handlerFinnishText';
import { BasePageModel } from './BasePageModel';

export class AssignmentControlsModel extends BasePageModel {
  public readonly assignToSelfButton: Locator;

  public readonly unassignButton: Locator;

  public constructor(page: Page) {
    super(page);
    this.assignToSelfButton = this.mainLandmark.getByRole('button', {
      name: getHandlerFinnishText('application.assignApplication'),
      exact: true,
    });
    this.unassignButton = this.mainLandmark.getByRole('button', {
      name: getHandlerFinnishText('application.unassignApplication'),
      exact: true,
    });
  }

  public async expectAssignedTo(handlerName: string): Promise<void> {
    await expect(
      this.mainLandmark.getByText(handlerName, { exact: true }).first()
    ).toBeVisible();
  }

  public async expectControlsHidden(): Promise<void> {
    await expect(this.assignToSelfButton).toBeHidden();
    await expect(this.unassignButton).toBeHidden();
  }

  public async clickAssignToSelf(): Promise<void> {
    await this.assignToSelfButton.click();
  }

  public async clickUnassign(): Promise<void> {
    await this.unassignButton.click();
  }

  public async expectConflictToastVisible(): Promise<void> {
    await expect(
      this.page.getByText(getHandlerFinnishText('application.assignConflict'))
    ).toBeVisible();
    await expect(
      this.page.getByText(
        getHandlerFinnishText('application.assignConflictText')
      )
    ).toBeVisible();
  }
}
