import { type Locator, expect } from '@playwright/test';
import type { Language } from 'shared/i18n/i18n';

import { NotificationPageModel } from './NotificationPageModel';

export class ThankYouPageModel extends NotificationPageModel {
  get activationLink(): Locator {
    return this.mainLandmark.getByTestId('activate');
  }

  async expectThankYouLoaded(lang: Language = 'fi'): Promise<void> {
    await this.expectLoaded('thankyou', lang);
  }

  getApplicationIdFromUrl(): string {
    const parsedUrl = new URL(this.page.url());
    const applicationId = parsedUrl.searchParams.get('id');
    if (!applicationId) {
      throw new Error(
        `Expected "id" query parameter on thank-you page URL, got "${this.page.url()}"`
      );
    }
    return applicationId;
  }

  async clickActivationLink(): Promise<string> {
    const applicationId = this.getApplicationIdFromUrl();
    await expect(this.activationLink).toBeVisible();
    await this.activationLink.click();
    return applicationId;
  }

  async clickGoToFrontPage(lang: Language = 'fi'): Promise<void> {
    await this.clickGoToFrontPageButton('thankyou', lang);
  }
}
