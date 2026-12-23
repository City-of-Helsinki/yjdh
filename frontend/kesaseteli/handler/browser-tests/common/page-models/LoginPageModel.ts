import { type Locator, type Page, expect } from '@playwright/test';

import { getHandlerFinnishText } from '../translations/handlerFinnishText';
import { BasePageModel } from './BasePageModel';

export class LoginPageModel extends BasePageModel {
  public readonly loginButton: Locator;

  public constructor(page: Page) {
    super(page);
    // Scope to `#main_content` because `shared/components/layout/Layout.tsx` currently
    // wraps `<Header>` inside `<main>`, exposing a second "Kirjaudu palveluun" button.
    this.loginButton = this.mainLandmark
      .locator('#main_content')
      .getByRole('button', {
        name: getHandlerFinnishText('header.loginLabel'),
      });
  }

  public async goto(query = ''): Promise<void> {
    await this.page.goto(`/login${query}`);
  }

  public async expectLoaded(): Promise<void> {
    await this.expectCoreLandmarksVisible();
    await expect(this.loginButton).toBeVisible();
  }

  public async clickLoginButton(): Promise<void> {
    await this.loginButton.click();
  }

  public async expectSessionExpiredNotification(): Promise<void> {
    await expect(
      this.mainLandmark.getByText(
        getHandlerFinnishText('loginPage.sessionExpiredLabel')
      )
    ).toBeVisible();
  }

  public async expectLogoutNotification(): Promise<void> {
    await expect(
      this.mainLandmark.getByText(
        getHandlerFinnishText('loginPage.logoutMessageLabel')
      )
    ).toBeVisible();
  }

  public async expectErrorNotification(): Promise<void> {
    await expect(
      this.mainLandmark.getByText(getHandlerFinnishText('loginPage.errorLabel'))
    ).toBeVisible();
  }

  public async expectDefaultInfoNotification(): Promise<void> {
    await expect(
      this.mainLandmark.getByText(getHandlerFinnishText('loginPage.infoLabel'))
    ).toBeVisible();
  }
}
