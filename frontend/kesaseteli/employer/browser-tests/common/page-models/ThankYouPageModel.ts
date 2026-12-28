import { type Locator, expect } from '@playwright/test';

import { getEmployerFinnishText } from '../translations/employerFinnishText';
import { BasePageModel } from './BasePageModel';

export class ThankYouPageModel extends BasePageModel {
  get heading(): Locator {
    return this.mainLandmark.getByRole('heading', {
      level: 1,
      name: getEmployerFinnishText('thankyouPage.header'),
    });
  }

  get addAnotherButton(): Locator {
    return this.mainLandmark.getByRole('button', {
      name: getEmployerFinnishText('thankyouPage.add_another'),
    });
  }

  get returnToDashboardButton(): Locator {
    return this.mainLandmark.getByRole('button', {
      name: getEmployerFinnishText('thankyouPage.return_to_dashboard'),
    });
  }

  async expectLoaded(employeeName?: string): Promise<void> {
    await this.waitForMainVisible();
    await expect(this.heading).toBeVisible();
    await expect(
      this.mainLandmark.getByText(
        getEmployerFinnishText('thankyouPage.thankyouMessageLabel')
      )
    ).toBeVisible();
    if (employeeName) {
      await expect(
        this.mainLandmark.getByText(
          getEmployerFinnishText('thankyouPage.success_message', {
            name: employeeName,
          })
        )
      ).toBeVisible();
    }
  }
}
