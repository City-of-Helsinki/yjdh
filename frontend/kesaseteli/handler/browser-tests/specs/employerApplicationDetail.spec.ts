import { expectNoWcagViolations } from '../common/accessibility/expectNoWcagViolations';
import { createEmployerApplication } from '../common/data/employerApplicationFactories';
import { createAssigneeUser } from '../common/data/userAndDashboardFactories';
import { expect, handlerTest } from '../common/fixtures/handlerTestFixtures';
import {
  mockEmployerApplicationDecisionEndpoints,
  mockEmployerApplicationDetailBundle,
  mockEmployerApplicationNotFound,
} from '../common/mocks/employerApplicationApiMocks';
import { getHandlerFinnishText } from '../common/translations/handlerFinnishText';

handlerTest.describe('Employer application detail', () => {
  handlerTest(
    'displays application sections and accepts an assigned application',
    async ({ page, employerApplicationDetailPage }) => {
      const application = createEmployerApplication({
        id: 'employer-detail-accept',
        status: 'application_handling' as ReturnType<
          typeof createEmployerApplication
        >['status'],
        assignee: createAssigneeUser(),
      });

      const detailController = await mockEmployerApplicationDetailBundle(page, {
        application,
      });
      let acceptRequestCount = 0;
      await mockEmployerApplicationDecisionEndpoints(page, detailController, {
        onAccept: () => {
          acceptRequestCount += 1;
        },
      });

      await employerApplicationDetailPage.goto(application.id);
      await employerApplicationDetailPage.expectLoaded();
      await employerApplicationDetailPage.expectAllCoreSectionsVisible();
      await expectNoWcagViolations(page, 'Employer application detail page');

      await employerApplicationDetailPage.acceptApplication();
      await expect.poll(() => acceptRequestCount).toBe(1);
    }
  );

  handlerTest(
    'requires rejection reason, shows other reason hint, and submits rejection',
    async ({
      page,
      employerApplicationDetailPage,
      rejectEmployerApplicationDialog,
    }) => {
      const application = createEmployerApplication({
        id: 'employer-detail-reject',
        status: 'application_handling' as ReturnType<
          typeof createEmployerApplication
        >['status'],
        assignee: createAssigneeUser(),
      });

      const detailController = await mockEmployerApplicationDetailBundle(page, {
        application,
      });
      let capturedRejectionReason: string | undefined;
      await mockEmployerApplicationDecisionEndpoints(page, detailController, {
        onReject: (payload) => {
          capturedRejectionReason = payload.rejection_reason;
        },
      });

      await employerApplicationDetailPage.goto(application.id);
      await employerApplicationDetailPage.expectLoaded();
      await employerApplicationDetailPage.openRejectDialog();

      await rejectEmployerApplicationDialog.expectOpen(
        getHandlerFinnishText('dialog.rejectEmployer.title')
      );
      await rejectEmployerApplicationDialog.expectSubmitDisabled();
      await expectNoWcagViolations(page, 'Reject employer application dialog');

      await rejectEmployerApplicationDialog.selectRejectionReason(
        getHandlerFinnishText('employerRejectionReasons.other')
      );
      await rejectEmployerApplicationDialog.expectOtherReasonHintVisible();
      await rejectEmployerApplicationDialog.confirmRejection();

      await expect.poll(() => capturedRejectionReason).toBe('other');
    }
  );

  handlerTest(
    'hides assignment controls, disables accept, and keeps reject enabled on ERROR_IN_PAYMENT',
    async ({ page, employerApplicationDetailPage, assignmentControls }) => {
      const application = createEmployerApplication({
        id: 'employer-detail-error-payment',
        status: 'error_in_payment' as ReturnType<
          typeof createEmployerApplication
        >['status'],
        assignee: null,
      });

      await mockEmployerApplicationDetailBundle(page, { application });

      await employerApplicationDetailPage.goto(application.id);
      await employerApplicationDetailPage.expectLoaded();
      await assignmentControls.expectControlsHidden();
      await expect(
        employerApplicationDetailPage.errorInPaymentHint
      ).toBeVisible();
      await expect(employerApplicationDetailPage.acceptButton).toBeDisabled();
      await expect(employerApplicationDetailPage.rejectButton).toBeEnabled();
    }
  );

  handlerTest(
    'shows not-found notification when backend returns 404',
    async ({ page, employerApplicationDetailPage }) => {
      await mockEmployerApplicationNotFound(page, 'missing-employer-id');
      await employerApplicationDetailPage.goto('missing-employer-id');
      await employerApplicationDetailPage.expectNotFoundAlert();
    }
  );
});
