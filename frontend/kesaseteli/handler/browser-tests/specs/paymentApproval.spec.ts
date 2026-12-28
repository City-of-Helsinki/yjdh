import { expectNoWcagViolations } from '../common/accessibility/expectNoWcagViolations';
import { createEmployerApplicationListItem } from '../common/data/employerApplicationFactories';
import { approverTest, expect } from '../common/fixtures/handlerTestFixtures';
import { mockEmployerApplicationsListEndpoint } from '../common/mocks/employerApplicationApiMocks';
import { mockApproverBulkActionEndpoints } from '../common/mocks/paymentApprovalApiMocks';
import { getHandlerFinnishText } from '../common/translations/handlerFinnishText';

approverTest.describe('Payment approval view (approver role)', () => {
  approverTest(
    'supports 3-tab workflow and bulk approve, reject, return to handler, and return to review',
    async ({ page, applicationListPage, rejectEmployerApplicationDialog }) => {
      const pendingReviewApp = createEmployerApplicationListItem({
        id: 'pay-pending-1',
        status: 'payment_review' as ReturnType<
          typeof createEmployerApplicationListItem
        >['status'],
        company: { name: 'Maksatus Oy', business_id: '3333333-3' },
        summer_vouchers: [
          {
            id: 'vp-1',
            employee_name: 'Kari Käsitelty',
            summer_voucher_serial_number: 'KS-PAY-001',
          },
        ],
      });
      const acceptedForPaymentApp = createEmployerApplicationListItem({
        id: 'pay-accepted-1',
        status: 'accepted_for_payment' as ReturnType<
          typeof createEmployerApplicationListItem
        >['status'],
        company: { name: 'Hyväksytty Oy', business_id: '4444444-4' },
        summer_vouchers: [
          {
            id: 'vp-2',
            employee_name: 'Sari Maksettu',
            summer_voucher_serial_number: 'KS-PAY-002',
          },
        ],
      });
      const rejectedProcessedApp = createEmployerApplicationListItem({
        id: 'pay-rejected-1',
        status: 'rejected' as ReturnType<
          typeof createEmployerApplicationListItem
        >['status'],
        company: { name: 'Hylätty Oy', business_id: '5555555-5' },
        summer_vouchers: [
          {
            id: 'vp-3',
            employee_name: 'Teppo Hylätty',
            summer_voucher_serial_number: 'KS-PAY-003',
          },
        ],
      });
      const paymentErrorApp = createEmployerApplicationListItem({
        id: 'pay-error-1',
        status: 'error_in_payment' as ReturnType<
          typeof createEmployerApplicationListItem
        >['status'],
        company: { name: 'Virhe Oy', business_id: '6666666-6' },
        summer_vouchers: [
          {
            id: 'vp-4',
            employee_name: 'Ville Virhe',
            summer_voucher_serial_number: 'KS-PAY-004',
          },
        ],
      });

      await mockEmployerApplicationsListEndpoint(page, {
        paymentReviewResults: [pendingReviewApp],
        processedResults: [acceptedForPaymentApp, rejectedProcessedApp],
        paymentErrorResults: [paymentErrorApp],
      });

      let acceptedIds: string[] = [];
      let rejectedPayload:
        | { application_ids: string[]; rejection_reason: string }
        | undefined;
      let returnedToHandlerIds: string[] = [];
      let returnedToReviewIds: string[] = [];

      await mockApproverBulkActionEndpoints(page, {
        onAcceptForPayment: (payload) => {
          acceptedIds = payload.application_ids;
        },
        onReject: (payload) => {
          rejectedPayload = payload;
        },
        onReturnToHandler: (payload) => {
          returnedToHandlerIds = payload.application_ids;
        },
        onReturnToReview: (payload) => {
          returnedToReviewIds = payload.application_ids;
        },
      });

      const pendingTabLabel = getHandlerFinnishText(
        'applicationList.tabs.pending'
      );
      const processedTabLabel = getHandlerFinnishText(
        'applicationList.tabs.processed'
      );
      const paymentErrorsTabLabel = getHandlerFinnishText(
        'applicationList.tabs.paymentErrors'
      );

      await applicationListPage.goto('/payment-approval');
      await applicationListPage.expectCoreLandmarksVisible();
      await applicationListPage.expectPageHeading(
        getHandlerFinnishText('header.approverApplicationsLabel')
      );
      await applicationListPage.expectTabCount(pendingTabLabel, 1);
      await applicationListPage.expectTabCount(processedTabLabel, 2);
      await applicationListPage.expectTabCount(paymentErrorsTabLabel, 1);

      // Pending tab: actions disabled until a row is selected.
      await expect(applicationListPage.bulkApproveButton).toBeDisabled();
      await expect(applicationListPage.bulkRejectButton).toBeDisabled();
      await expect(
        applicationListPage.bulkReturnToHandlerButton
      ).toBeDisabled();
      await expectNoWcagViolations(page, 'Payment approval - Pending tab');

      // Bulk approve.
      await applicationListPage.selectRowCheckbox('Maksatus Oy');
      await expect(applicationListPage.bulkApproveButton).toBeEnabled();
      await applicationListPage.bulkApproveButton.click();
      await applicationListPage.confirmBulkActionDialog();
      await expect.poll(() => acceptedIds).toEqual(['pay-pending-1']);
      await expect(
        page.getByText(
          getHandlerFinnishText('applicationList.bulkApproveSuccess', {
            count: 1,
          })
        )
      ).toBeVisible();
      await expect(applicationListPage.bulkApproveButton).toBeDisabled();

      // Bulk reject with structured reason.
      await applicationListPage.selectRowCheckbox('Maksatus Oy');
      await applicationListPage.bulkRejectButton.click();
      const bulkRejectLabel = getHandlerFinnishText(
        'applicationList.bulkRejectSubmit'
      );
      await rejectEmployerApplicationDialog.expectOpen(bulkRejectLabel);
      await rejectEmployerApplicationDialog.expectSubmitDisabled(
        bulkRejectLabel
      );
      await rejectEmployerApplicationDialog.selectRejectionReason(
        getHandlerFinnishText('employerRejectionReasons.tax_debt')
      );
      await rejectEmployerApplicationDialog.confirmRejection(bulkRejectLabel);
      await expect
        .poll(() => rejectedPayload)
        .toEqual({
          application_ids: ['pay-pending-1'],
          rejection_reason: 'tax_debt',
        });
      await expect(
        page.getByText(
          getHandlerFinnishText('applicationList.bulkRejectSuccess', {
            count: 1,
          })
        )
      ).toBeVisible();

      // Bulk return to handler.
      await applicationListPage.selectRowCheckbox('Maksatus Oy');
      await applicationListPage.bulkReturnToHandlerButton.click();
      await applicationListPage.confirmBulkActionDialog();
      await expect.poll(() => returnedToHandlerIds).toEqual(['pay-pending-1']);
      await expect(
        page.getByText(
          getHandlerFinnishText('applicationList.bulkReturnToHandlerSuccess', {
            count: 1,
          })
        )
      ).toBeVisible();

      // Processed tab: return to review only enabled when all selected rows are accepted_for_payment.
      await applicationListPage.selectTab(processedTabLabel);
      await expectNoWcagViolations(page, 'Payment approval - Processed tab');

      await applicationListPage.selectRowCheckbox('Hylätty Oy');
      await expect(applicationListPage.bulkReturnToReviewButton).toBeDisabled();
      await applicationListPage.selectRowCheckbox('Hylätty Oy');

      await applicationListPage.selectRowCheckbox('Hyväksytty Oy');
      await expect(applicationListPage.bulkReturnToReviewButton).toBeEnabled();
      await applicationListPage.bulkReturnToReviewButton.click();
      await applicationListPage.confirmBulkActionDialog();
      await expect.poll(() => returnedToReviewIds).toEqual(['pay-accepted-1']);
      await expect(
        page.getByText(
          getHandlerFinnishText(
            'applicationList.bulkReturnToPaymentReviewSuccess',
            { count: 1 }
          )
        )
      ).toBeVisible();

      // Payment Errors tab: shows info notification and no selection checkboxes.
      await applicationListPage.selectTab(paymentErrorsTabLabel);
      await expect(
        applicationListPage.activeTabPanel.getByText(
          getHandlerFinnishText('applicationList.paymentErrorsInfo')
        )
      ).toBeVisible();
      await applicationListPage.expectRowVisible('Virhe Oy');
      await applicationListPage.expectNoSelectionCheckboxes();
      await expectNoWcagViolations(
        page,
        'Payment approval - Payment Errors tab'
      );
    }
  );
});
