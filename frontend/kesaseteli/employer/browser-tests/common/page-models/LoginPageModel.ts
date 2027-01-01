import { type Locator, expect } from '@playwright/test';

import { getEmployerFinnishText } from '../translations/employerFinnishText';
import { BasePageModel } from './BasePageModel';

export class LoginPageModel extends BasePageModel {
  get loginButton(): Locator {
    return this.mainLandmark.getByRole('button', {
      name: getEmployerFinnishText('header.loginLabel'),
    });
  }

  async goto(queryString = ''): Promise<void> {
    await this.page.goto(`/login${queryString}`);
  }

  async expectLoaded(): Promise<void> {
    await this.waitForMainVisible();
    await expect(this.loginButton).toBeVisible();
  }

  async expectNotification(expectedLabel: string): Promise<void> {
    await expect(this.mainLandmark.getByText(expectedLabel)).toBeVisible();
  }

  async clickLoginButton(): Promise<void> {
    await this.loginButton.click();
  }
}
