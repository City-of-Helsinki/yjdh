import { type Locator, expect } from '@playwright/test';

import { getEmployerFinnishText } from '../translations/employerFinnishText';
import { BasePageModel } from './BasePageModel';

export class EmployerApplicationDetailPageModel extends BasePageModel {
  get heading(): Locator {
    return this.mainLandmark.getByRole('heading', {
      name: getEmployerFinnishText('handlerApplication.title'),
    });
  }

  get noVouchersIndicator(): Locator {
    return this.mainLandmark.getByTestId('no-vouchers');
  }

  get notFoundNotification(): Locator {
    return this.mainLandmark.getByText(
      getEmployerFinnishText('handlerApplication.notFound')
    );
  }

  get unreadMessagesNotification(): Locator {
    return this.mainLandmark.getByText(
      getEmployerFinnishText('newMessages.title')
    );
  }

  get multiVoucherNotification(): Locator {
    return this.mainLandmark.getByText(
      getEmployerFinnishText('handlerApplication.multipleVouchersNotification')
    );
  }

  get messagesHeading(): Locator {
    return this.mainLandmark.getByRole('heading', {
      name: getEmployerFinnishText('handlerApplication.messages'),
    });
  }

  async goto(applicationId: string): Promise<void> {
    await this.page.goto(`/applications/${applicationId}`);
  }

  async expectLoaded(): Promise<void> {
    await this.waitForMainVisible();
    await expect(this.heading).toBeVisible();
  }

  async expectCoreSectionsVisible(): Promise<void> {
    await expect(
      this.mainLandmark.getByRole('heading', {
        name: getEmployerFinnishText(
          'handlerApplication.employerCompanySectionTitle'
        ),
      })
    ).toBeVisible();
    await expect(
      this.mainLandmark.getByRole('heading', {
        name: getEmployerFinnishText('handlerApplication.contact_person'),
      })
    ).toBeVisible();
    await expect(
      this.mainLandmark.getByRole('heading', {
        name: getEmployerFinnishText('handlerApplication.payment'),
      })
    ).toBeVisible();
  }

  getVoucherTab(number: number): Locator {
    return this.mainLandmark.getByRole('tab', {
      name: getEmployerFinnishText('handlerApplication.voucherTab', { number }),
    });
  }
}
