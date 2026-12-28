import { expectNoWcagViolations } from '../common/accessibility/expectNoWcagViolations';
import {
  createHandlerEmployerApplication,
  createSummerVoucher,
} from '../common/data/employerApplicationFactories';
import { createExternalMessage } from '../common/data/externalMessageFactories';
import { employerTest, expect } from '../common/fixtures/employerTestFixtures';
import { mockEmployerApplicationsApi } from '../common/mocks/employerApplicationApiMocks';
import {
  mockExternalMessages,
  mockExternalMessagesNotFound,
  mockMarkMessagesRead,
  mockUnreadMessagesCounts,
} from '../common/mocks/externalMessagesApiMocks';
import { getEmployerFinnishText } from '../common/translations/employerFinnishText';

employerTest.describe('Employer application detail view', () => {
  employerTest(
    'renders single-voucher application sections and passes WCAG scan',
    async ({ page, applicationDetailPage }) => {
      const application = createHandlerEmployerApplication({
        id: 'app-detail-1',
        is_separate_invoicer: true,
        invoicer_name: 'Laskuttaja Liisa',
        invoicer_email: 'laskutus@example.fi',
        invoicer_phone_number: '040 5556666',
      });

      await mockEmployerApplicationsApi(page, {
        initialApplications: [application],
      });
      await mockExternalMessages(page, { 'app-detail-1': [] });

      await applicationDetailPage.goto('app-detail-1');
      await applicationDetailPage.expectLoaded();
      await applicationDetailPage.expectCoreSectionsVisible();
      await expect(
        applicationDetailPage.mainLandmark.getByText('Iines Insinööri')
      ).toBeVisible();
      await expect(
        applicationDetailPage.mainLandmark.getByText('Laskuttaja Liisa')
      ).toBeVisible();

      await expectNoWcagViolations(page, 'Employer application detail view');
    }
  );

  employerTest(
    'renders tabbed interface and notification for legacy multi-voucher application',
    async ({ page, applicationDetailPage }) => {
      const multiVoucherApp = createHandlerEmployerApplication({
        id: 'app-multi',
        summer_vouchers: [
          {
            ...createSummerVoucher({
              id: 'voucher-1',
              employee_name: 'Ensimmäinen Nuori',
            }),
            attachments: [],
          },
          {
            ...createSummerVoucher({
              id: 'voucher-2',
              employee_name: 'Toinen Nuori',
            }),
            attachments: [],
          },
        ],
      });

      await mockEmployerApplicationsApi(page, {
        initialApplications: [multiVoucherApp],
      });
      await mockExternalMessages(page, { 'app-multi': [] });

      await applicationDetailPage.goto('app-multi');
      await applicationDetailPage.expectLoaded();
      await expect(
        applicationDetailPage.multiVoucherNotification
      ).toBeVisible();

      await expect(
        applicationDetailPage.mainLandmark.getByText('Ensimmäinen Nuori')
      ).toBeVisible();
      await applicationDetailPage.getVoucherTab(2).click();
      await expect(
        applicationDetailPage.mainLandmark.getByText('Toinen Nuori')
      ).toBeVisible();

      await expectNoWcagViolations(
        page,
        'Employer application detail (multi-voucher)'
      );
    }
  );

  employerTest(
    'renders no-vouchers notification and application details when application has zero vouchers',
    async ({ page, applicationDetailPage }) => {
      const emptyApp = createHandlerEmployerApplication({
        id: 'app-zero-vouchers',
        summer_vouchers: [],
      });

      await mockEmployerApplicationsApi(page, {
        initialApplications: [emptyApp],
      });
      await mockExternalMessages(page, { 'app-zero-vouchers': [] });

      await applicationDetailPage.goto('app-zero-vouchers');
      await applicationDetailPage.expectLoaded();
      await expect(applicationDetailPage.noVouchersIndicator).toBeVisible();
      await expect(applicationDetailPage.noVouchersIndicator).toContainText(
        getEmployerFinnishText('handlerApplication.noVouchersNotification')
      );
      await applicationDetailPage.expectCoreSectionsVisible();

      await expectNoWcagViolations(
        page,
        'Employer application detail (zero vouchers)'
      );
    }
  );

  employerTest(
    'displays external messages, unread notification, and marks messages as read automatically',
    async ({ page, applicationDetailPage }) => {
      const markedReadIds: string[] = [];
      const appWithMessages = createHandlerEmployerApplication({
        id: 'app-messages',
      });

      await mockEmployerApplicationsApi(page, {
        initialApplications: [appWithMessages],
      });
      await mockUnreadMessagesCounts(page, { 'app-messages': 2 });
      await mockExternalMessages(page, {
        'app-messages': [
          createExternalMessage({
            id: 'msg-1',
            target_id: 'app-messages',
            content: 'Hei,\nToimittakaa allekirjoitettu työsopimus.',
          }),
        ],
      });
      await mockMarkMessagesRead(page, (id) => markedReadIds.push(id));

      await applicationDetailPage.goto('app-messages');
      await applicationDetailPage.expectLoaded();

      await expect(
        applicationDetailPage.unreadMessagesNotification
      ).toBeVisible();
      await expect(applicationDetailPage.messagesHeading).toBeVisible();
      await expect(
        applicationDetailPage.mainLandmark.getByText(
          'Toimittakaa allekirjoitettu työsopimus.'
        )
      ).toBeVisible();

      await expect.poll(() => markedReadIds).toEqual(['app-messages']);
    }
  );

  employerTest(
    'renders not-found alert when application does not exist',
    async ({ page, applicationDetailPage }) => {
      await mockEmployerApplicationsApi(page, { initialApplications: [] });
      await mockExternalMessagesNotFound(page, 'missing-id');

      await applicationDetailPage.goto('missing-id');
      await applicationDetailPage.expectLoaded();
      await expect(applicationDetailPage.notFoundNotification).toBeVisible();
    }
  );

  employerTest.describe('Mobile viewport (390x844)', () => {
    employerTest.use({ viewport: { width: 390, height: 844 } });

    employerTest(
      'shows dismissible unread notification on mobile and renders sections cleanly',
      async ({ page, applicationDetailPage }) => {
        const appWithUnread = createHandlerEmployerApplication({
          id: 'app-mobile-detail',
        });

        await mockEmployerApplicationsApi(page, {
          initialApplications: [appWithUnread],
        });
        await mockUnreadMessagesCounts(page, { 'app-mobile-detail': 1 });
        await mockExternalMessages(page, {
          'app-mobile-detail': [
            createExternalMessage({
              id: 'msg-mobile-1',
              target_id: 'app-mobile-detail',
              content: 'Tärkeä viesti mobiilinäkymässä.',
            }),
          ],
        });
        await mockMarkMessagesRead(page);

        await applicationDetailPage.goto('app-mobile-detail');
        await applicationDetailPage.expectLoaded();
        await applicationDetailPage.expectCoreSectionsVisible();

        const closeNotificationButton = page.getByRole('button', {
          name: /sulje/i,
        });
        await expect(
          applicationDetailPage.unreadMessagesNotification
        ).toBeVisible();
        await expect(closeNotificationButton).toBeVisible();
        await closeNotificationButton.click();
        await expect(
          applicationDetailPage.unreadMessagesNotification
        ).toBeHidden();

        await expect(
          applicationDetailPage.mainLandmark.getByText(
            getEmployerFinnishText('handlerApplication.messages')
          )
        ).toBeVisible();
      }
    );
  });
});
