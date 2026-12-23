import { createEmployerApplication } from '../common/data/employerApplicationFactories';
import { DEFAULT_HANDLER_USER } from '../common/data/userAndDashboardFactories';
import { expect, handlerTest } from '../common/fixtures/handlerTestFixtures';
import {
  mockEmployerApplicationAssignmentEndpoints,
  mockEmployerApplicationDetailBundle,
} from '../common/mocks/employerApplicationApiMocks';

handlerTest.describe('Application assignment controls', () => {
  handlerTest(
    'assigns an unassigned application to self and unassigns it again',
    async ({ page, employerApplicationDetailPage, assignmentControls }) => {
      const initialModifiedAt = '2026-06-10T10:00:00Z';
      const application = createEmployerApplication({
        id: 'employer-assign-1',
        status: 'submitted' as ReturnType<
          typeof createEmployerApplication
        >['status'],
        assignee: null,
        modified_at: initialModifiedAt,
      });

      const detailController = await mockEmployerApplicationDetailBundle(page, {
        application,
      });

      let capturedAssignPayload: { modified_at?: string } | undefined;
      let unassignRequestCount = 0;

      await mockEmployerApplicationAssignmentEndpoints(page, detailController, {
        onAssign: (payload) => {
          capturedAssignPayload = payload;
        },
        onUnassign: () => {
          unassignRequestCount += 1;
        },
      });

      await employerApplicationDetailPage.goto(application.id);
      await employerApplicationDetailPage.expectLoaded();
      await expect(assignmentControls.assignToSelfButton).toBeVisible();

      await assignmentControls.clickAssignToSelf();
      await expect
        .poll(() => capturedAssignPayload?.modified_at)
        .toBe(initialModifiedAt);
      await assignmentControls.expectAssignedTo(DEFAULT_HANDLER_USER.name);
      await expect(assignmentControls.unassignButton).toBeVisible();

      await assignmentControls.clickUnassign();
      await expect.poll(() => unassignRequestCount).toBe(1);
      await expect(assignmentControls.assignToSelfButton).toBeVisible();
    }
  );

  handlerTest.fixme(
    'shows conflict toast when assign returns HTTP 409',
    async ({ page, employerApplicationDetailPage, assignmentControls }) => {
      // REAL APP BUG caught by Playwright: `HDSToastContainer` sets
      // `enableMultiContainer` with `containerId="HDSToastContainer"`
      // (`frontend/shared/src/components/toast/ToastContainer.tsx:14-15`),
      // so bare `toast.error(...)` in `useAssignApplicationMutation.ts:51`
      // is silently dropped and never displayed in the browser.
      // Re-enable once `useAssignApplicationMutation` uses `showErrorToast`
      // (or passes `{ containerId: HDSToastContainerId }`).
      const application = createEmployerApplication({
        id: 'employer-assign-conflict',
        status: 'submitted' as ReturnType<
          typeof createEmployerApplication
        >['status'],
        assignee: null,
      });

      const detailController = await mockEmployerApplicationDetailBundle(page, {
        application,
      });
      await mockEmployerApplicationAssignmentEndpoints(page, detailController, {
        assignStatus: 409,
      });

      await employerApplicationDetailPage.goto(application.id);
      await employerApplicationDetailPage.expectLoaded();
      await assignmentControls.clickAssignToSelf();
      await assignmentControls.expectConflictToastVisible();
    }
  );
});
