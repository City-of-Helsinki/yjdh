import { type Locator, type Page, expect } from '@playwright/test';

import { getHandlerFinnishText } from '../translations/handlerFinnishText';
import { BasePageModel } from './BasePageModel';

export class EmployerApplicationDetailPageModel extends BasePageModel {
  public readonly pageHeading: Locator;

  public readonly notFoundAlert: Locator;

  public readonly statusSectionHeading: Locator;

  public readonly companySectionHeading: Locator;

  public readonly voucherSectionHeading: Locator;

  public readonly youthInfoSectionHeading: Locator;

  public readonly contactPersonSectionHeading: Locator;

  public readonly paymentSectionHeading: Locator;

  public readonly invoicerSectionHeading: Locator;

  public readonly actionsHeading: Locator;

  public readonly acceptButton: Locator;

  public readonly rejectButton: Locator;

  public readonly acceptConfirmDialog: Locator;

  public readonly errorInPaymentHint: Locator;

  public readonly attachmentsAccordionButton: Locator;

  public readonly notesAccordionButton: Locator;

  public readonly timelineList: Locator;

  public constructor(page: Page) {
    super(page);
    // Detail pages currently render non-h1 heading levels (h2 -> h4).
    // Assert role="heading" + accessible name without level until heading
    // hierarchy is normalized to h1 -> h2 -> h3 in a follow-up.
    this.pageHeading = this.getHeadingAnyLevel(
      getHandlerFinnishText('handlerApplication.title')
    );
    this.notFoundAlert = this.mainLandmark.getByText(
      getHandlerFinnishText('handlerApplication.notFound')
    );
    this.statusSectionHeading = this.getHeadingAnyLevel(
      getHandlerFinnishText('handlerApplication.application')
    );
    this.companySectionHeading = this.getHeadingAnyLevel(
      getHandlerFinnishText('handlerApplication.employerCompanySectionTitle')
    );
    this.voucherSectionHeading = this.getHeadingAnyLevel(
      new RegExp(
        `^${getHandlerFinnishText('handlerApplication.voucherTitle')}(?:\\s|$)`
      )
    );
    this.youthInfoSectionHeading = this.getHeadingAnyLevel(
      getHandlerFinnishText('handlerApplication.youthApplicationTitle')
    );
    this.contactPersonSectionHeading = this.getHeadingAnyLevel(
      getHandlerFinnishText('handlerApplication.contact_person')
    );
    this.paymentSectionHeading = this.getHeadingAnyLevel(
      getHandlerFinnishText('handlerApplication.payment')
    );
    this.invoicerSectionHeading = this.getHeadingAnyLevel(
      getHandlerFinnishText('handlerApplication.invoicer')
    );
    this.actionsHeading = this.getHeadingAnyLevel(
      getHandlerFinnishText('handlerApplication.actionsTitle')
    );
    this.acceptButton = this.mainLandmark.getByRole('button', {
      name: getHandlerFinnishText('handlerApplication.accept'),
      exact: true,
    });
    this.rejectButton = this.mainLandmark.getByRole('button', {
      name: getHandlerFinnishText('handlerApplication.reject'),
      exact: true,
    });
    this.acceptConfirmDialog = page.getByRole('dialog');
    this.errorInPaymentHint = this.mainLandmark.getByText(
      getHandlerFinnishText(
        'handlerApplication.statusTooltip.employer.errorInPaymentActionHint'
      )
    );
    this.attachmentsAccordionButton = this.mainLandmark.getByRole('button', {
      name: new RegExp(
        `^${getHandlerFinnishText('handlerApplication.attachmentsTitle')}`
      ),
    });
    this.notesAccordionButton = this.mainLandmark.getByRole('button', {
      name: getHandlerFinnishText('handlerNotes.sectionTitle'),
      exact: true,
    });
    this.timelineList = this.mainLandmark.getByRole('list');
  }

  public async goto(applicationId: string): Promise<void> {
    await this.page.goto(`/employer-applications/${applicationId}`);
  }

  public async expectLoaded(): Promise<void> {
    await this.expectCoreLandmarksVisible();
    await expect(this.pageHeading).toBeVisible();
  }

  public async expectAllCoreSectionsVisible(): Promise<void> {
    // EmployerApplicationHandlerView passes `withoutTitle` to EmployerApplicationStatusSection
    // in single-voucher layouts, so check the status card region label ("Tila") directly.
    await expect(
      this.mainLandmark.getByText(
        getHandlerFinnishText('applicationList.columns.status'),
        { exact: true }
      )
    ).toBeVisible();
    await expect(this.companySectionHeading).toBeVisible();
    await expect(this.voucherSectionHeading).toBeVisible();
    await expect(this.youthInfoSectionHeading).toBeVisible();
    await expect(this.contactPersonSectionHeading).toBeVisible();
    await expect(this.paymentSectionHeading).toBeVisible();
    await expect(this.actionsHeading).toBeVisible();
    await expect(this.attachmentsAccordionButton).toBeVisible();
    await expect(this.notesAccordionButton).toBeVisible();
  }

  public async expectNotFoundAlert(): Promise<void> {
    await expect(this.notFoundAlert).toBeVisible();
  }

  public async acceptApplication(): Promise<void> {
    await this.acceptButton.click();
    await expect(this.acceptConfirmDialog).toBeVisible();
    await this.acceptConfirmDialog
      .getByRole('button', {
        name: getHandlerFinnishText('dialog.accept.submit'),
        exact: true,
      })
      .click();
  }

  public async openRejectDialog(): Promise<void> {
    await this.rejectButton.click();
  }
}
