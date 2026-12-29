import { type Locator, expect } from '@playwright/test';
import type { Language } from 'shared/i18n/i18n';

import { getYouthText } from '../translations/youthText';
import { BasePageModel } from './BasePageModel';

export type YouthNotificationPageType =
  | 'thankyou'
  | 'emailInUse'
  | 'alreadyAssigned'
  | 'activated'
  | 'accepted'
  | 'expired'
  | 'alreadyActivated'
  | 'inadmissibleData';

export class NotificationPageModel extends BasePageModel {
  getHeading(type: YouthNotificationPageType, lang: Language = 'fi'): Locator {
    return this.mainLandmark.getByRole('heading', {
      name: getYouthText(`notificationPages.${type}.title`, { lang }),
    });
  }

  getGoToFrontPageButton(
    type: YouthNotificationPageType,
    lang: Language = 'fi'
  ): Locator {
    return this.mainLandmark.getByRole('button', {
      name: getYouthText(`notificationPages.${type}.goToFrontendPage`, {
        lang,
      }),
    });
  }

  async expectLoaded(
    type: YouthNotificationPageType,
    lang: Language = 'fi'
  ): Promise<void> {
    await this.expectCoreLandmarksVisible();
    await expect(this.getHeading(type, lang)).toBeVisible();
  }

  async clickGoToFrontPageButton(
    type: YouthNotificationPageType,
    lang: Language = 'fi'
  ): Promise<void> {
    await this.getGoToFrontPageButton(type, lang).click();
  }
}
