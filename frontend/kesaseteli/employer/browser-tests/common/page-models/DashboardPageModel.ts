import { type Locator, expect } from '@playwright/test';

import { getEmployerFinnishText } from '../translations/employerFinnishText';
import { BasePageModel } from './BasePageModel';

export class DashboardPageModel extends BasePageModel {
  get heading(): Locator {
    return this.mainLandmark.getByRole('heading', {
      level: 1,
      name: getEmployerFinnishText('dashboard.header'),
    });
  }

  get createNewApplicationButton(): Locator {
    return this.mainLandmark.getByRole('button', {
      name: getEmployerFinnishText('thankyouPage.createNewApplication'),
    });
  }

  get downloadExcelButton(): Locator {
    return this.mainLandmark.getByRole('button', {
      name: getEmployerFinnishText('dashboard.downloadExcelButton'),
    });
  }

  get applicationsTable(): Locator {
    return this.mainLandmark.getByRole('table');
  }

  get onlyMineToggle(): Locator {
    return this.mainLandmark.getByRole('button', {
      name: 'Omat hakemukset',
    });
  }

  get yearFilterButton(): Locator {
    return this.mainLandmark.getByRole('combobox', {
      name: 'Hae vuoden mukaan',
    });
  }

  async goto(): Promise<void> {
    await this.page.goto('/');
  }

  async expectLoaded(): Promise<void> {
    await this.waitForMainVisible();
    await expect(this.heading).toBeVisible();
    await expect(this.applicationsTable).toBeVisible();
  }

  getRowByEmployeeName(employeeName: string): Locator {
    return this.applicationsTable.getByRole('row').filter({
      hasText: employeeName,
    });
  }

  async clickEditApplication(employeeName?: string): Promise<void> {
    if (employeeName) {
      await this.getRowByEmployeeName(employeeName)
        .getByRole('button', {
          name: new RegExp(
            getEmployerFinnishText('application.buttons.edit'),
            'i'
          ),
        })
        .click();
      return;
    }

    await this.applicationsTable
      .getByRole('button', {
        name: new RegExp(
          getEmployerFinnishText('application.buttons.edit'),
          'i'
        ),
      })
      .first()
      .click();
  }

  async selectYearFilter(optionLabel: string): Promise<void> {
    const option = this.page.getByRole('option', {
      name: optionLabel,
      exact: true,
    });
    // HDS Select ignores open/close toggles within 200 ms of the previous toggle
    // (`lastToggleCommand`), so retry opening if a fast sequential selection hits the guard.
    await expect(async () => {
      if (
        (await this.yearFilterButton.getAttribute('aria-expanded')) !== 'true'
      ) {
        await this.yearFilterButton.click();
      }
      await expect(option).toBeVisible({ timeout: 500 });
    }).toPass({ timeout: 5000 });
    await option.click();
  }

  async toggleOnlyMine(): Promise<void> {
    await this.onlyMineToggle.click();
  }

  async goToPage(pageNumber: number): Promise<void> {
    await this.mainLandmark
      .getByRole('navigation', {
        name: getEmployerFinnishText('utility.pagination'),
      })
      .getByRole('link', {
        name: new RegExp(`^Sivu ${pageNumber}$`, 'i'),
      })
      .click();
  }
}
