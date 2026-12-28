import { type Locator, expect } from '@playwright/test';

import { getEmployerFinnishText } from '../translations/employerFinnishText';
import { BasePageModel } from './BasePageModel';

export class WizardShellPageModel extends BasePageModel {
  get heading(): Locator {
    return this.mainLandmark.getByRole('heading', {
      level: 1,
      name: getEmployerFinnishText('application.new'),
    });
  }

  get cancelButton(): Locator {
    return this.mainLandmark.getByTestId('cancel-button');
  }

  get deleteButton(): Locator {
    return this.mainLandmark.getByTestId('delete-button');
  }

  get previousButton(): Locator {
    return this.mainLandmark.getByTestId('previous-button');
  }

  get nextButton(): Locator {
    return this.mainLandmark.getByTestId('next-button');
  }

  async expectLoaded(): Promise<void> {
    await this.waitForMainVisible();
    await expect(this.heading).toBeVisible();
    await expect(this.nextButton).toBeVisible();
  }

  async clickSaveAndContinue(): Promise<void> {
    await this.nextButton.click();
  }

  async clickSendApplication(): Promise<void> {
    await expect(this.nextButton).toContainText(
      getEmployerFinnishText('application.buttons.last')
    );
    await this.nextButton.click();
  }

  async clickPrevious(): Promise<void> {
    await this.previousButton.click();
  }

  async clickCancel(): Promise<void> {
    await this.cancelButton.click();
  }

  async clickDelete(): Promise<void> {
    await this.deleteButton.click();
  }

  async clickStep(stepNumber: 1 | 2): Promise<void> {
    const label =
      stepNumber === 1
        ? getEmployerFinnishText('application.step1.name')
        : getEmployerFinnishText('application.step2.name');
    await this.mainLandmark
      .getByRole('button', { name: new RegExp(label, 'i') })
      .first()
      .click();
  }
}
