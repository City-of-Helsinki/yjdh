import { type Locator, type Page, expect } from '@playwright/test';

import { getHandlerFinnishText } from '../translations/handlerFinnishText';
import { BasePageModel } from './BasePageModel';

export class ApplicationListPageModel extends BasePageModel {
  public readonly tabList: Locator;

  public readonly activeTabPanel: Locator;

  public readonly filterSection: Locator;

  public readonly assignedToMeCheckbox: Locator;

  public readonly applicationsTable: Locator;

  public readonly bulkApproveButton: Locator;

  public readonly bulkRejectButton: Locator;

  public readonly bulkReturnToHandlerButton: Locator;

  public readonly bulkReturnToReviewButton: Locator;

  public readonly bulkConfirmDialog: Locator;

  public constructor(page: Page) {
    super(page);
    this.tabList = this.mainLandmark.getByRole('tablist');
    this.activeTabPanel = this.mainLandmark.getByRole('tabpanel');
    this.filterSection = this.activeTabPanel.getByRole('region', {
      name: getHandlerFinnishText('applicationList.filterTitle'),
    });
    this.assignedToMeCheckbox = this.filterSection.getByRole('checkbox', {
      name: getHandlerFinnishText('applicationList.filterAssignedToMe'),
    });
    this.applicationsTable = this.activeTabPanel.getByRole('table');
    this.bulkApproveButton = this.activeTabPanel.getByRole('button', {
      name: getHandlerFinnishText('applicationList.bulkApproveSubmit'),
    });
    this.bulkRejectButton = this.activeTabPanel.getByRole('button', {
      name: getHandlerFinnishText('applicationList.bulkRejectSubmit'),
    });
    this.bulkReturnToHandlerButton = this.activeTabPanel.getByRole('button', {
      name: getHandlerFinnishText('applicationList.bulkReturnToHandlerSubmit'),
    });
    this.bulkReturnToReviewButton = this.activeTabPanel.getByRole('button', {
      name: getHandlerFinnishText(
        'applicationList.bulkReturnToPaymentReviewSubmit'
      ),
    });
    this.bulkConfirmDialog = page.getByRole('dialog');
  }

  public getTab(tabLabel: string): Locator {
    return this.tabList.getByRole('tab', {
      name: new RegExp(`^${tabLabel}\\s*\\(\\d+\\)$`),
    });
  }

  public async goto(routePath: string): Promise<void> {
    await this.page.goto(routePath);
  }

  public async expectPageHeading(title: string): Promise<void> {
    await expect(this.getHeading(1, title)).toBeVisible();
  }

  public async selectTab(tabLabel: string): Promise<void> {
    await this.getTab(tabLabel).click();
  }

  public async expectTabSelected(tabLabel: string): Promise<void> {
    await expect(this.getTab(tabLabel)).toHaveAttribute(
      'aria-selected',
      'true'
    );
  }

  public async expectTabCount(tabLabel: string, count: number): Promise<void> {
    await expect(
      this.tabList.getByRole('tab', {
        name: `${tabLabel} (${count})`,
        exact: true,
      })
    ).toBeVisible();
  }

  public async toggleStatusOption(statusLabel: string): Promise<void> {
    // HDS multi-select renders active status filters as removable chip buttons.
    await this.filterSection
      .getByRole('button', { name: `Poista valinta "${statusLabel}".` })
      .click();
  }

  public async toggleAssignedToMeFilter(): Promise<void> {
    await this.assignedToMeCheckbox.click();
  }

  public async sortByColumn(columnLabel: string): Promise<void> {
    await this.applicationsTable
      .getByRole('columnheader', { name: columnLabel })
      .getByRole('button')
      .click();
  }

  public async selectRowCheckbox(rowText: string): Promise<void> {
    const row = this.applicationsTable
      .getByRole('row')
      .filter({ hasText: rowText });
    await row.getByRole('checkbox').click();
  }

  public async openApplicationByLinkText(linkText: string): Promise<void> {
    await this.applicationsTable
      .getByRole('link', { name: linkText, exact: true })
      .click();
  }

  public async expectRowVisible(text: string): Promise<void> {
    await expect(
      this.applicationsTable.getByRole('row').filter({ hasText: text })
    ).toBeVisible();
  }

  public async expectNoSelectionCheckboxes(): Promise<void> {
    await expect(this.applicationsTable.getByRole('checkbox')).toHaveCount(0);
  }

  public async confirmBulkActionDialog(): Promise<void> {
    await expect(this.bulkConfirmDialog).toBeVisible();
    await this.bulkConfirmDialog
      .getByRole('button', {
        name: getHandlerFinnishText('utility.save'),
        exact: true,
      })
      .click();
  }
}
