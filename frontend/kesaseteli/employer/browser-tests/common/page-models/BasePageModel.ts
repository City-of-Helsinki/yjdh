import { type Locator, type Page, expect } from '@playwright/test';

export abstract class BasePageModel {
  protected readonly page: Page;

  constructor(page: Page) {
    this.page = page;
  }

  get mainLandmark(): Locator {
    return this.page.getByTestId('main_content');
  }

  get headerLandmark(): Locator {
    return this.page.getByTestId('header');
  }

  get footerLandmark(): Locator {
    return this.page.locator('footer');
  }

  async waitForMainVisible(): Promise<void> {
    await expect(this.mainLandmark).toBeVisible();
  }

  async waitForLoadingFinished(): Promise<void> {
    await expect(
      this.page.getByTestId('hidden-loading-indicator')
    ).toBeHidden();
  }

  async expectCoreLandmarksVisible(): Promise<void> {
    await expect(this.headerLandmark).toBeVisible();
    await expect(this.mainLandmark).toBeVisible();
    await expect(this.footerLandmark).toBeVisible();
  }
}
