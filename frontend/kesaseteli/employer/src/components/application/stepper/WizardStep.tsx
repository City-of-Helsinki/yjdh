import useWizard from 'kesaseteli/employer/hooks/wizard/useWizard';
import { useTranslation } from 'next-i18next';
import * as React from 'react';

import { $StepCircle, $StepContainer, $StepTitle } from './Stepper.sc';

type Props = { title: string; index?: number };

const WizardStep: React.FC<Props> = ({ title, index = 0 }) => {
  const { t } = useTranslation();
  const { activeStep, lastCompletedStep, goToStep } = useWizard();
  const lastCompleted = lastCompletedStep ?? activeStep - 1;
  const isActive = index <= lastCompleted + 1;

  const goToIndexStep = (): void => {
    if (index <= lastCompleted + 1) {
      goToStep(index);
    }
  };

  return (
    <$StepContainer
      onClick={goToIndexStep}
      isActive={isActive}
      role="button"
      aria-disabled={!isActive}
      tabIndex={0}
      onKeyPress={(event: React.KeyboardEvent) => {
        if (event.key === 'Enter' || event.key === ' ') {
          goToIndexStep();
        }
      }}
    >
      <span className="sr-only">
        {t('common:application.wizardStepButton')}{' '}
      </span>
      <$StepCircle isActive={isActive}>{index + 1}</$StepCircle>
      <$StepTitle isActive={isActive}>{title}</$StepTitle>
    </$StepContainer>
  );
};

export default WizardStep;
