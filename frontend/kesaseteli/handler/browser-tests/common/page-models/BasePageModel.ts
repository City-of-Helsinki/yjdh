import { type Locator, type Page, expect } from '@playwright/test';

import { getHandlerFinnishText } from '../translations/handlerFinnishText';

export type HeadingLevel = 1 | 2 | 3 | 4 | 5 | 6;

/**
 * Shared WCAG 2.2 AA accessibility-first base page model.
 * Exposes landmark, notification, and semantic heading/region helpers so every
 * page model navigates the same way a screen reader does.
 */
export class BasePageModel {
  public readonly page: Page;

  public readonly skipToContentLink: Locator;

  public readonly bannerLandmark: Locator;

  public readonly mainLandmark: Locator;

  public readonly footerLandmark: Locator;

  public readonly alertNotifications: Locator;

  public readonly statusNotifications: Locator;

  public constructor(page: Page) {
    this.page = page;
    this.skipToContentLink = page.getByRole('link', {
      name: getHandlerFinnishText('header.linkSkipToContent'),
    });
    this.mainLandmark = page.getByRole('main');
    // Known ARIA landmark defect in `frontend/shared/src/components/layout/Layout.tsx`:
    // `<Layout>` renders `<main>` around `<Header>` and `<Footer>`, causing browsers
    // to drop `banner` and `contentinfo` landmark roles. Scope header/footer to their
    // semantic tags inside `mainLandmark` until `Layout.tsx` is fixed in shared code.
    this.bannerLandmark = this.mainLandmark.locator('header').first();
    this.footerLandmark = this.mainLandmark.locator('footer').first();
    this.alertNotifications = page.getByRole('alert');
    this.statusNotifications = page.getByRole('status');
  }

  public getHeading(level: HeadingLevel, name: string | RegExp): Locator {
    return this.mainLandmark.getByRole('heading', { level, name });
  }

  public getHeadingAnyLevel(name: string | RegExp): Locator {
    return this.mainLandmark.getByRole('heading', { name });
  }

  public getNamedRegion(name: string | RegExp): Locator {
    return this.mainLandmark.getByRole('region', { name });
  }

  public async expectCoreLandmarksVisible(): Promise<void> {
    await expect(this.bannerLandmark).toBeVisible();
    await expect(this.mainLandmark).toBeVisible();
    await expect(this.footerLandmark).toBeVisible();
  }
}
