import { expectNoWcagViolations } from '../common/accessibility/expectNoWcagViolations';
import {
  createYouthApplication,
  createYouthApplicationListItem,
} from '../common/data/youthApplicationFactories';
import { expect, handlerTest } from '../common/fixtures/handlerTestFixtures';
import {
  mockYouthApplicationDetailBundle,
  mockYouthApplicationsListEndpoint,
} from '../common/mocks/youthApplicationApiMocks';
import { getHandlerFinnishText } from '../common/translations/handlerFinnishText';

handlerTest.describe('Youth applications list', () => {
  handlerTest(
    'renders pending and processed tabs, sorts, and navigates to detail',
    async ({ page, applicationListPage, youthApplicationDetailPage }) => {
      const pendingYouthApplication = createYouthApplicationListItem({
        id: 'youth-pending-1',
        status: 'application_handling' as ReturnType<
          typeof createYouthApplicationListItem
        >['status'],
        first_name: 'Liisa',
        last_name: 'Nuori',
        social_security_number: '150510A9012',
      });
      const processedYouthApplication = createYouthApplicationListItem({
        id: 'youth-processed-1',
        status: 'accepted' as ReturnType<
          typeof createYouthApplicationListItem
        >['status'],
        first_name: 'Kalle',
        last_name: 'Hyväksytty',
        social_security_number: '160610A9023',
      });

      const recordedRequests: URL[] = [];
      await mockYouthApplicationsListEndpoint(page, {
        pendingResults: [pendingYouthApplication],
        processedResults: [processedYouthApplication],
        onRequest: (url) => recordedRequests.push(url),
      });
      await mockYouthApplicationDetailBundle(page, {
        application: createYouthApplication({
          id: 'youth-pending-1',
          status: 'application_handling' as ReturnType<
            typeof createYouthApplication
          >['status'],
          first_name: 'Liisa',
          last_name: 'Nuori',
          social_security_number: '150510A9012',
        }),
      });

      const pendingTabLabel = getHandlerFinnishText(
        'applicationList.tabs.pending'
      );
      const processedTabLabel = getHandlerFinnishText(
        'applicationList.tabs.processed'
      );

      await applicationListPage.goto('/youth-applications');
      await applicationListPage.expectCoreLandmarksVisible();
      await applicationListPage.expectPageHeading(
        getHandlerFinnishText('header.youthApplicationsLabel')
      );
      await applicationListPage.expectTabCount(pendingTabLabel, 1);
      await applicationListPage.expectTabCount(processedTabLabel, 1);
      await applicationListPage.expectRowVisible('Liisa Nuori');
      await expectNoWcagViolations(page, 'Youth applications list page');

      await applicationListPage.sortByColumn(
        getHandlerFinnishText('applicationList.columns.applicantName')
      );
      await expect
        .poll(() =>
          recordedRequests.some((url) =>
            (url.searchParams.get('ordering') ?? '').includes('first_name')
          )
        )
        .toBe(true);

      await applicationListPage.selectTab(processedTabLabel);
      await applicationListPage.expectRowVisible('Kalle Hyväksytty');

      await applicationListPage.selectTab(pendingTabLabel);
      await applicationListPage.openApplicationByLinkText('150510A9012');
      await page.waitForURL(/\/youth-applications\/youth-pending-1$/);
      await youthApplicationDetailPage.expectLoaded();
    }
  );
});
