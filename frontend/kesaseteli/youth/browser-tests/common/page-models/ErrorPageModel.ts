import { expect } from '@playwright/test';
import type { Language } from 'shared/i18n/i18n';

import { getYouthText } from '../translations/youthText';
import { BasePageModel } from './BasePageModel';

export class ErrorPageModel extends BasePageModel {
  async expectServerErrorLoaded(lang: Language = 'fi'): Promise<void> {
    await this.expectCoreLandmarksVisible();
    await expect(
      this.mainLandmark.getByRole('heading', {
        name: getYouthText('errorPage.title', { lang }),
      })
    ).toBeVisible();
  }

  async expectNotFoundLoaded(lang: Language = 'fi'): Promise<void> {
    await this.expectCoreLandmarksVisible();
    await expect(
      this.mainLandmark.getByRole('heading', {
        name: getYouthText('404Page.pageNotFoundLabel', { lang }),
      })
    ).toBeVisible();
  }
}
