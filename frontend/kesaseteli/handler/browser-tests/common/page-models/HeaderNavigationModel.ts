import { type Locator, type Page, expect } from '@playwright/test';

import { getHandlerFinnishText } from '../translations/handlerFinnishText';
import { BasePageModel } from './BasePageModel';

export class HeaderNavigationModel extends BasePageModel {
  public readonly primaryNavigation: Locator;

  public readonly appTitleLink: Locator;

  public readonly dashboardNavLink: Locator;

  public readonly youthApplicationsNavLink: Locator;

  public readonly employerApplicationsNavLink: Locator;

  public readonly paymentApprovalNavLink: Locator;

  public readonly loginButton: Locator;

  public readonly logoutButton: Locator;

  public constructor(page: Page) {
    super(page);
    this.primaryNavigation = this.bannerLandmark.getByRole('navigation');
    this.appTitleLink = this.bannerLandmark.getByRole('link', {
      name: getHandlerFinnishText('appName'),
    });
    this.dashboardNavLink = this.primaryNavigation.getByRole('link', {
      name: getHandlerFinnishText('header.dashboardLabel'),
      exact: true,
    });
    this.youthApplicationsNavLink = this.primaryNavigation.getByRole('link', {
      name: getHandlerFinnishText('header.youthApplicationsLabel'),
      exact: true,
    });
    this.employerApplicationsNavLink = this.primaryNavigation.getByRole(
      'link',
      {
        name: getHandlerFinnishText('header.employerApplicationsLabel'),
        exact: true,
      }
    );
    this.paymentApprovalNavLink = this.primaryNavigation.getByRole('link', {
      name: getHandlerFinnishText('header.approverApplicationsLabel'),
      exact: true,
    });
    this.loginButton = this.bannerLandmark.getByRole('button', {
      name: getHandlerFinnishText('header.loginLabel'),
    });
    this.logoutButton = this.bannerLandmark.getByRole('button', {
      name: getHandlerFinnishText('header.logoutLabel'),
    });
  }

  public getUserMenuButton(userName: string): Locator {
    const prefix = getHandlerFinnishText('header.userAriaLabelPrefix');
    return this.bannerLandmark.getByRole('button', {
      name: `${prefix} ${userName}`,
    });
  }

  public async expectNavigationLinks({
    includePaymentApproval,
  }: {
    includePaymentApproval: boolean;
  }): Promise<void> {
    await expect(this.dashboardNavLink).toBeVisible();
    await expect(this.youthApplicationsNavLink).toBeVisible();
    await expect(this.employerApplicationsNavLink).toBeVisible();

    await (includePaymentApproval
      ? expect(this.paymentApprovalNavLink).toBeVisible()
      : expect(this.paymentApprovalNavLink).toBeHidden());
  }

  public async expectAuthenticatedUserName(userName: string): Promise<void> {
    await expect(this.getUserMenuButton(userName)).toBeVisible();
  }
}
