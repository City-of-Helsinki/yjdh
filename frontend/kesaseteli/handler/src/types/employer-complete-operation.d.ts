import { EmployerApplicationRejectionReason } from 'kesaseteli/handler/constants/rejection-reasons';

type EmployerCompleteOperation =
  | { type: 'accept' }
  | {
      type: 'reject';
      rejection_reason: EmployerApplicationRejectionReason;
    };

export default EmployerCompleteOperation;
