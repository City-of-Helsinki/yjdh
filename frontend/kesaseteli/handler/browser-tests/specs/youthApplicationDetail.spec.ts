import { expectNoWcagViolations } from '../common/accessibility/expectNoWcagViolations';
import { createYouthApplication } from '../common/data/youthApplicationFactories';
import { expect, handlerTest } from '../common/fixtures/handlerTestFixtures';
import {
  mockYouthApplicationDetailBundle,
  mockYouthApplicationNotFound,
} from '../common/mocks/youthApplicationApiMocks';

handlerTest.describe('Youth application detail', () => {
  handlerTest(
    'displays youth application form, target group, attachments, notes, and timeline',
    async ({ page, youthApplicationDetailPage }) => {
      const application = createYouthApplication({
        id: 'youth-detail-1',
        first_name: 'Matti',
        last_name: 'Meikäläinen',
      });

      await mockYouthApplicationDetailBundle(page, { application });

      await youthApplicationDetailPage.goto(application.id);
      await youthApplicationDetailPage.expectLoaded();
      await youthApplicationDetailPage.expectCoreSectionsVisible();
      // Both the youth application details section and the VTJ info section display the name.
      await expect(
        youthApplicationDetailPage.applicationSection.getByText(
          'Matti Meikäläinen'
        )
      ).toHaveCount(2);
      await expect(
        youthApplicationDetailPage.applicationSection.getByText(
          '9.-luokkalaiset'
        )
      ).toBeVisible();
      await expectNoWcagViolations(page, 'Youth application detail page');
    }
  );

  handlerTest(
    'shows not-found notification when backend returns 404',
    async ({ page, youthApplicationDetailPage }) => {
      await mockYouthApplicationNotFound(page, 'missing-youth-id');
      await youthApplicationDetailPage.goto('missing-youth-id');
      await youthApplicationDetailPage.expectNotFoundAlert();
    }
  );
});
