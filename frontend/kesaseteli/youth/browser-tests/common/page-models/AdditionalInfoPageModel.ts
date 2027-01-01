import { type Locator, expect } from '@playwright/test';
import type AdditionalInfoReasonType from 'kesaseteli-shared/types/additional-info-reason-type';
import type { Language } from 'shared/i18n/i18n';

import { getYouthText } from '../translations/youthText';
import type { AdditionalInfoFormInput } from '../types/youthApplication';
import { BasePageModel } from './BasePageModel';

export type AdditionalInfoNotificationType = 'confirmed' | 'sent' | 'notFound';

export class AdditionalInfoPageModel extends BasePageModel {
  get container(): Locator {
    return this.mainLandmark.getByTestId('additional-info');
  }

  get form(): Locator {
    return this.container.getByTestId('additional-info-form');
  }

  get reasonsDropdownButton(): Locator {
    return this.form.getByRole('combobox', {
      name: /otsikko|rubrik|title/i,
    });
  }

  getDescriptionInput(lang: Language = 'fi'): Locator {
    return this.form.getByRole('textbox', {
      name: new RegExp(
        getYouthText('additionalInfo.form.additional_info_description', {
          lang,
        }),
        'i'
      ),
    });
  }

  getSendButton(lang: Language = 'fi'): Locator {
    return this.form.getByRole('button', {
      name: new RegExp(
        getYouthText('additionalInfo.form.sendButton', { lang }),
        'i'
      ),
    });
  }

  getNotificationHeading(
    type: AdditionalInfoNotificationType,
    lang: Language = 'fi'
  ): Locator {
    return this.container.getByRole('heading', {
      name: getYouthText(`additionalInfo.notification.${type}`, {
        lang,
      }).trim(),
    });
  }

  async goto(applicationId?: string, lang: Language = 'fi'): Promise<void> {
    const prefix = lang === 'fi' ? '' : `/${lang}`;
    const query = applicationId
      ? `?id=${encodeURIComponent(applicationId)}`
      : '';
    await this.page.goto(`${prefix}/additional_info${query}`);
  }

  async expectFormLoaded(lang: Language = 'fi'): Promise<void> {
    await this.expectCoreLandmarksVisible();
    await expect(this.container).toBeVisible();
    await expect(
      this.container.getByRole('heading', {
        name: getYouthText('additionalInfo.title', { lang }),
      })
    ).toBeVisible();
    await expect(this.form).toBeVisible();
  }

  async expectNotification(
    type: AdditionalInfoNotificationType,
    lang: Language = 'fi'
  ): Promise<void> {
    await this.expectCoreLandmarksVisible();
    await expect(this.getNotificationHeading(type, lang)).toBeVisible();
  }

  async selectReasons(
    reasons: AdditionalInfoReasonType[],
    lang: Language = 'fi'
  ): Promise<void> {
    await this.reasonsDropdownButton.click();
    for (const reason of reasons) {
      const label = getYouthText(`additionalInfo.reasons.${reason}`, { lang });
      await this.page.getByRole('option', { name: label }).first().click();
    }
    // Close dropdown so MultiSelectDropdown commits draftSelectedValues to react-hook-form.
    await this.reasonsDropdownButton.click();
  }

  async fillDescription(text: string, lang: Language = 'fi'): Promise<void> {
    await this.getDescriptionInput(lang).fill(text);
  }

  async clickSend(lang: Language = 'fi'): Promise<void> {
    await this.getSendButton(lang).click();
  }

  async submitAdditionalInfo(
    input: AdditionalInfoFormInput,
    lang: Language = 'fi'
  ): Promise<void> {
    await this.expectFormLoaded(lang);
    await this.selectReasons(input.additional_info_user_reasons, lang);
    await this.fillDescription(input.additional_info_description, lang);
    await this.clickSend(lang);
    await this.expectNotification('sent', lang);
  }
}
