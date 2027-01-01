import { type Locator, expect } from '@playwright/test';

import { getEmployerFinnishText } from '../translations/employerFinnishText';
import { BasePageModel } from './BasePageModel';

export class HeaderNavigationModel extends BasePageModel {
  get appTitleLink(): Locator {
    return this.headerLandmark
      .getByRole('link', { name: getEmployerFinnishText('appName') })
      .first();
  }

  get loginButton(): Locator {
    return this.headerLandmark.getByRole('button', {
      name: getEmployerFinnishText('header.loginLabel'),
    });
  }

  get languageMenuButton(): Locator {
    return this.headerLandmark.getByRole('button', {
      name: /kieli|språk|language|suomeksi|på svenska|in english|fi|sv|en/i,
    });
  }

  async clickAppTitle(): Promise<void> {
    await this.appTitleLink.click();
  }

  async changeLanguage(targetLabel: string | RegExp): Promise<void> {
    await this.headerLandmark
      .getByRole('button', { name: targetLabel })
      .or(this.headerLandmark.getByRole('link', { name: targetLabel }))
      .first()
      .click();
  }

  async expectUserDisplayed(userName: string): Promise<void> {
    await expect(
      this.headerLandmark.getByText(new RegExp(userName, 'i'))
    ).toBeVisible();
  }

  async openUserMenuAndLogout(): Promise<void> {
    await this.headerLandmark
      .getByRole('button', {
        name: new RegExp(
          getEmployerFinnishText('header.userAriaLabelPrefix'),
          'i'
        ),
      })
      .click();
    await this.page
      .getByRole('button', {
        name: getEmployerFinnishText('header.logoutLabel'),
      })
      .or(
        this.page.getByRole('link', {
          name: getEmployerFinnishText('header.logoutLabel'),
        })
      )
      .click();
  }

  async expectFooterLinksVisible(): Promise<void> {
    await expect(
      this.footerLandmark.getByRole('link', {
        name: getEmployerFinnishText('footer.accessibilityStatement'),
      })
    ).toBeVisible();
    await expect(
      this.footerLandmark.getByRole('link', {
        name: getEmployerFinnishText('cookieSettings'),
      })
    ).toBeVisible();
  }
}
