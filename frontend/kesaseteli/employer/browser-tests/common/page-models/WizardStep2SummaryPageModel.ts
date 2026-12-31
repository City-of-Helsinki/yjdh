import { type Locator, expect } from '@playwright/test';

import { getEmployerFinnishText } from '../translations/employerFinnishText';
import { BasePageModel } from './BasePageModel';

export class WizardStep2SummaryPageModel extends BasePageModel {
  get summaryContainer(): Locator {
    return this.mainLandmark.getByTestId('application-summary');
  }

  get termsCheckbox(): Locator {
    return this.mainLandmark.getByRole('checkbox', {
      name: /olen lukenut palvelun käyttöehdot ja hyväksyn ne\./i,
    });
  }

  async expectLoaded(): Promise<void> {
    await this.waitForMainVisible();
    await expect(
      this.mainLandmark.getByRole('heading', {
        name: getEmployerFinnishText('application.step2.header'),
      })
    ).toBeVisible();
    await expect(this.summaryContainer).toBeVisible();
  }

  async expectFieldText(
    testId: string,
    expectedText: string | RegExp
  ): Promise<void> {
    await expect(this.summaryContainer.getByTestId(testId)).toContainText(
      expectedText
    );
  }

  async acceptTermsAndConditions(): Promise<void> {
    await this.termsCheckbox.check();
  }
}
