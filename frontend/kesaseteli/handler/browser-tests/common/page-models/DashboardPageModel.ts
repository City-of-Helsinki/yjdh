import { type Locator, type Page, expect } from '@playwright/test';

import { getHandlerFinnishText } from '../translations/handlerFinnishText';
import { BasePageModel } from './BasePageModel';

export class DashboardPageModel extends BasePageModel {
  public readonly youthApplicationsCardHeading: Locator;

  public readonly employerApplicationsCardHeading: Locator;

  public readonly youthApplicationsButton: Locator;

  public readonly employerApplicationsButton: Locator;

  public constructor(page: Page) {
    super(page);
    const youthLabel = getHandlerFinnishText('header.youthApplicationsLabel');
    const employerLabel = getHandlerFinnishText(
      'header.employerApplicationsLabel'
    );

    this.youthApplicationsCardHeading = this.mainLandmark.getByRole('heading', {
      name: youthLabel,
      exact: true,
    });
    this.employerApplicationsCardHeading = this.mainLandmark.getByRole(
      'heading',
      {
        name: employerLabel,
        exact: true,
      }
    );
    this.youthApplicationsButton = this.mainLandmark.getByRole('button', {
      name: youthLabel,
      exact: true,
    });
    this.employerApplicationsButton = this.mainLandmark.getByRole('button', {
      name: employerLabel,
      exact: true,
    });
  }

  public async goto(): Promise<void> {
    await this.page.goto('/');
  }

  public async expectWelcomeHeading(userName: string): Promise<void> {
    const expectedHeading = getHandlerFinnishText('header.welcome', {
      name: userName,
    });
    await expect(this.getHeading(1, expectedHeading)).toBeVisible();
  }

  public async expectYouthApplicationCounts({
    pending,
    processed,
  }: {
    pending: number;
    processed: number;
  }): Promise<void> {
    const expectedText = getHandlerFinnishText('dashboard.pendingProcessed', {
      pending,
      processed,
    });
    const youthCard = this.youthApplicationsCardHeading.locator('..');
    await expect(youthCard.getByText(expectedText)).toBeVisible();
  }

  public async expectEmployerApplicationCounts({
    pending,
    processed,
  }: {
    pending: number;
    processed: number;
  }): Promise<void> {
    const expectedText = getHandlerFinnishText('dashboard.pendingProcessed', {
      pending,
      processed,
    });
    const employerCard = this.employerApplicationsCardHeading.locator('..');
    await expect(employerCard.getByText(expectedText)).toBeVisible();
  }

  public async openYouthApplications(): Promise<void> {
    await this.youthApplicationsButton.click();
  }

  public async openEmployerApplications(): Promise<void> {
    await this.employerApplicationsButton.click();
  }
}
