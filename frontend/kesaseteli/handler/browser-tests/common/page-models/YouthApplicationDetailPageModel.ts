import { type Locator, type Page, expect } from '@playwright/test';

import { getHandlerFinnishText } from '../translations/handlerFinnishText';
import { BasePageModel } from './BasePageModel';

export class YouthApplicationDetailPageModel extends BasePageModel {
  public readonly applicationSection: Locator;

  public readonly pageHeading: Locator;

  public readonly notFoundAlert: Locator;

  public readonly attachmentsAccordionButton: Locator;

  public readonly notesAccordionButton: Locator;

  public readonly timelineList: Locator;

  public constructor(page: Page) {
    super(page);
    const titleText = getHandlerFinnishText('handlerApplication.title');
    this.applicationSection = this.getNamedRegion(titleText);
    // Detail pages currently render non-h1 heading levels (h3 on youth detail).
    // Assert role="heading" + accessible name without level until heading
    // hierarchy is normalized to h1 -> h2 -> h3 in a follow-up.
    this.pageHeading = this.getHeadingAnyLevel(titleText);
    this.notFoundAlert = this.mainLandmark.getByText(
      getHandlerFinnishText('handlerApplication.notFound')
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
    await this.page.goto(`/youth-applications/${applicationId}`);
  }

  public async expectLoaded(): Promise<void> {
    await this.expectCoreLandmarksVisible();
    await expect(this.pageHeading).toBeVisible();
  }

  public async expectCoreSectionsVisible(): Promise<void> {
    await expect(this.applicationSection).toBeVisible();
    await expect(this.attachmentsAccordionButton).toBeVisible();
    await expect(this.notesAccordionButton).toBeVisible();
  }

  public async expectNotFoundAlert(): Promise<void> {
    await expect(this.notFoundAlert).toBeVisible();
  }
}
