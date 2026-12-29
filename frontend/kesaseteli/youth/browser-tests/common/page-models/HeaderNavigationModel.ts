import { type Locator, expect } from '@playwright/test';
import type { Language } from 'shared/i18n/i18n';

import { getYouthText } from '../translations/youthText';
import { BasePageModel } from './BasePageModel';

export class HeaderNavigationModel extends BasePageModel {
  getAppTitleLink(lang: Language = 'fi'): Locator {
    return this.headerLandmark
      .getByRole('link', { name: getYouthText('appName', { lang }) })
      .first();
  }

  get mobileMenuButton(): Locator {
    return this.headerLandmark.getByRole('button', {
      name: /valikko|menyn|menu/i,
    });
  }

  async expectAppTitleVisible(lang: Language = 'fi'): Promise<void> {
    await expect(this.getAppTitleLink(lang)).toBeVisible();
  }

  async changeLanguage(targetLang: Language): Promise<void> {
    const label = getYouthText(`languages.${targetLang}`, { lang: 'fi' });
    const directLanguageControl = this.headerLandmark
      .getByRole('button', { name: label })
      .or(this.headerLandmark.getByRole('link', { name: label }))
      .first();

    if (
      await directLanguageControl
        .isVisible({ timeout: 1000 })
        .catch(() => false)
    ) {
      await directLanguageControl.click();
      return;
    }

    // Mobile / collapsed header: open the language menu button or mobile menu.
    const languageSelectorButton = this.headerLandmark
      .getByRole('button', {
        name: /valitse kieli|ändra språk|ändra språk|select language|fi|sv|en/i,
      })
      .first();
    if (
      await languageSelectorButton
        .isVisible({ timeout: 1000 })
        .catch(() => false)
    ) {
      await languageSelectorButton.click();
      await this.page
        .getByRole('button', { name: label })
        .or(this.page.getByRole('link', { name: label }))
        .or(this.page.getByRole('menuitem', { name: label }))
        .first()
        .click();
      return;
    }

    await this.mobileMenuButton.click();
    await this.page
      .getByRole('button', { name: label })
      .or(this.page.getByRole('link', { name: label }))
      .first()
      .click();
  }

  async expectFooterLinksVisible(lang: Language = 'fi'): Promise<void> {
    await expect(
      this.footerLandmark.getByRole('link', {
        name: getYouthText('footer.contactUs', { lang }),
      })
    ).toBeVisible();
    await expect(
      this.footerLandmark.getByRole('link', {
        name: getYouthText('footer.registerInformation', { lang }),
      })
    ).toBeVisible();
    await expect(
      this.footerLandmark.getByRole('link', {
        name: getYouthText('footer.information', { lang }),
      })
    ).toBeVisible();
    await expect(
      this.footerLandmark.getByRole('link', {
        name: getYouthText('footer.accessibilityStatement', { lang }),
      })
    ).toBeVisible();
    await expect(
      this.footerLandmark.getByRole('link', {
        name: getYouthText('cookieSettings', { lang }),
      })
    ).toBeVisible();
  }
}
