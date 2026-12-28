import { type Locator, expect } from '@playwright/test';

import { getEmployerFinnishText } from '../translations/employerFinnishText';
import { BasePageModel } from './BasePageModel';

export class NoOrganisationPageModel extends BasePageModel {
  get logoutButton(): Locator {
    return this.mainLandmark.getByRole('button', {
      name: getEmployerFinnishText('noOrganisationPage.logoutButton'),
    });
  }

  async expectLoaded(): Promise<void> {
    await this.waitForMainVisible();
    await expect(
      this.mainLandmark.getByText(
        getEmployerFinnishText('noOrganisationPage.header')
      )
    ).toBeVisible();
    await expect(
      this.mainLandmark.getByText(
        getEmployerFinnishText('noOrganisationPage.content')
      )
    ).toBeVisible();
    await expect(this.logoutButton).toBeVisible();
  }
}
