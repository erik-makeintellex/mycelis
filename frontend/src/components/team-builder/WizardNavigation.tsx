/**
 * WizardNavigation - Step indicator and navigation for team building wizard
 *
 * Features:
 * - Visual step progress indicator
 * - Step validation status display
 * - Click-to-navigate (when steps are unlocked)
 * - Responsive design for different screen sizes
 * - Integrates with the team builder workflow provider
 */

import React from 'react';
import { Check, Circle, AlertCircle, Lock } from 'lucide-react';
import { useStepContext, useValidationContext, type WizardStep } from '../../contexts/TeamBuilderWorkflow';

interface StepDefinition {
  key: WizardStep;
  title: string;
  subtitle: string;
  icon?: React.ReactNode;
}

const WIZARD_STEPS: StepDefinition[] = [
  {
    key: 'mission',
    title: 'Mission & Cadence',
    subtitle: 'Define outcomes and schedule'
  },
  {
    key: 'lead',
    title: 'Team Lead Charter',
    subtitle: 'Reporting and escalation plan'
  },
  {
    key: 'rhythm',
    title: 'Operating Rhythm',
    subtitle: 'Workflow triggers & routing'
  },
  {
    key: 'agents',
    title: 'Agent Blueprint',
    subtitle: 'Roles and capabilities'
  },
  {
    key: 'guidelines',
    title: 'Guidelines & Guardrails',
    subtitle: 'Tone, safety, and policies'
  },
  {
    key: 'review',
    title: 'Review & Launch',
    subtitle: 'Playbook & deployment'
  }
];

interface WizardNavigationProps {
  onStepClick?: (step: WizardStep) => void;
  className?: string;
}

export const WizardNavigation: React.FC<WizardNavigationProps> = ({
  onStepClick,
  className = ''
}) => {
  const { currentStep, completedSteps, goToStep } = useStepContext();
  const { stepErrors } = useValidationContext();

  const handleStepClick = (step: WizardStep, stepIndex: number) => {
    const currentIndex = WIZARD_STEPS.findIndex(s => s.key === currentStep);
    const isClickable = stepIndex <= currentIndex + 1; // Can go to current step, previous steps, or next step

    if (isClickable) {
      goToStep(step);
      onStepClick?.(step);
    }
  };

  const getStepStatus = (step: WizardStep, stepIndex: number) => {
    const currentIndex = WIZARD_STEPS.findIndex(s => s.key === currentStep);
    const isCompleted = completedSteps.has(step);
    const isCurrent = currentStep === step;
    const hasErrors = stepErrors[step]?.length > 0;
    const isLocked = stepIndex > currentIndex + 1;

    if (isCompleted) return 'completed';
    if (isCurrent && hasErrors) return 'current-error';
    if (isCurrent) return 'current';
    if (hasErrors && stepIndex <= currentIndex) return 'error';
    if (isLocked) return 'locked';
    return 'pending';
  };

  const getStepIcon = (step: WizardStep, stepIndex: number) => {
    const status = getStepStatus(step, stepIndex);

    switch (status) {
      case 'completed':
        return <Check className="w-5 h-5 text-green-400" />;
      case 'current-error':
      case 'error':
        return <AlertCircle className="w-5 h-5 text-red-400" />;
      case 'locked':
        return <Lock className="w-4 h-4 text-gray-500" />;
      default:
        return <Circle className="w-5 h-5 text-gray-400" />;
    }
  };

  const getStepStyles = (step: WizardStep, stepIndex: number) => {
    const status = getStepStatus(step, stepIndex);
    const currentIndex = WIZARD_STEPS.findIndex(s => s.key === currentStep);
    const isClickable = stepIndex <= currentIndex + 1;

    const baseStyles = `
      flex items-center p-4 rounded-lg transition-all duration-200 cursor-pointer
      border-2 relative overflow-hidden
    `;

    const statusStyles = {
      completed: 'bg-green-500/10 border-green-500/30 hover:bg-green-500/20',
      'current-error': 'bg-red-500/10 border-red-500/50 ring-2 ring-red-500/20',
      current: 'bg-blue-electric/10 border-blue-electric/50 ring-2 ring-blue-electric/20',
      error: 'bg-red-500/10 border-red-500/30 hover:bg-red-500/20',
      locked: 'bg-gray-800/30 border-gray-700/30 cursor-not-allowed opacity-50',
      pending: 'bg-navy-medium/50 border-gray-600/30 hover:bg-navy-medium/70'
    };

    const clickableStyles = isClickable && status !== 'locked'
      ? 'hover:scale-[1.02] hover:shadow-lg'
      : '';

    return `${baseStyles} ${statusStyles[status]} ${clickableStyles}`;
  };

  const getConnectorStyles = (stepIndex: number) => {
    if (stepIndex === WIZARD_STEPS.length - 1) return 'hidden';

    const nextStep = WIZARD_STEPS[stepIndex + 1];
    const currentStepCompleted = completedSteps.has(WIZARD_STEPS[stepIndex].key);
    const nextStepStatus = getStepStatus(nextStep.key, stepIndex + 1);

    const isActive = currentStepCompleted || nextStepStatus === 'current' || nextStepStatus === 'current-error';

    return `
      absolute left-1/2 transform -translate-x-1/2
      w-0.5 h-6 mt-2 transition-colors duration-300
      ${isActive ? 'bg-blue-electric' : 'bg-gray-600'}
    `;
  };

  return (
    <div className={`w-full h-full bg-navy-deep border-r border-gray-700 flex flex-col ${className}`}>
      {/* Header */}
      <div className="p-6 border-b border-gray-700">
        <h2 className="text-xl font-bold text-text-primary mb-2">
          Build Your Team
        </h2>
        <p className="text-text-secondary text-sm">
          Follow the steps to create a specialized agent team
        </p>
      </div>

      {/* Progress Overview */}
      <div className="p-6 border-b border-gray-700/50">
        <div className="flex justify-between items-center mb-3">
          <span className="text-sm text-text-secondary">Progress</span>
          <span className="text-sm font-medium text-blue-electric">
            {completedSteps.size}/{WIZARD_STEPS.length}
          </span>
        </div>
        <div className="w-full bg-gray-700 rounded-full h-2 overflow-hidden">
          <div
            className="h-full bg-gradient-to-r from-blue-electric to-purple-500 transition-all duration-500 ease-out"
            style={{ width: `${(completedSteps.size / WIZARD_STEPS.length) * 100}%` }}
          />
        </div>
      </div>

      {/* Steps List */}
      <div className="flex-1 overflow-y-auto p-4 space-y-3">
        {WIZARD_STEPS.map((step, index) => {
          const status = getStepStatus(step.key, index);
          const currentIndex = WIZARD_STEPS.findIndex(s => s.key === currentStep);
          const isClickable = index <= currentIndex + 1 && status !== 'locked';

          return (
            <div key={step.key} className="relative">
              <button
                onClick={() => handleStepClick(step.key, index)}
                disabled={!isClickable}
                className={getStepStyles(step.key, index)}
                style={{ width: '100%', textAlign: 'left' }}
              >
                {/* Step Icon */}
                <div className="flex-shrink-0 mr-4">
                  {getStepIcon(step.key, index)}
                </div>

                {/* Step Content */}
                <div className="flex-1 min-w-0">
                  <div className="flex items-center justify-between mb-1">
                    <h3 className={`font-semibold text-sm truncate ${
                      status === 'current' || status === 'current-error'
                        ? 'text-text-primary'
                        : status === 'completed'
                        ? 'text-green-400'
                        : status === 'locked'
                        ? 'text-gray-500'
                        : 'text-text-secondary'
                    }`}>
                      {step.title}
                    </h3>

                    {/* Step Number */}
                    <span className={`
                      text-xs px-2 py-0.5 rounded-full font-medium
                      ${status === 'current' || status === 'current-error'
                        ? 'bg-blue-electric text-navy-deep'
                        : status === 'completed'
                        ? 'bg-green-500 text-white'
                        : 'bg-gray-600 text-gray-300'
                      }
                    `}>
                      {index + 1}
                    </span>
                  </div>

                  <p className={`text-xs leading-relaxed ${
                    status === 'locked'
                      ? 'text-gray-500'
                      : 'text-text-tertiary'
                  }`}>
                    {step.subtitle}
                  </p>

                  {/* Error indicator */}
                  {(status === 'error' || status === 'current-error') && (
                    <div className="mt-2">
                      <span className="text-xs text-red-400 bg-red-500/10 px-2 py-0.5 rounded">
                        {stepErrors[step.key]?.length || 0} issue{stepErrors[step.key]?.length !== 1 ? 's' : ''}
                      </span>
                    </div>
                  )}
                </div>

                {/* Current step indicator */}
                {status === 'current' || status === 'current-error' ? (
                  <div className="absolute left-0 top-0 w-1 h-full bg-blue-electric rounded-r" />
                ) : null}
              </button>

              {/* Connector Line */}
              <div className={getConnectorStyles(index)} />
            </div>
          );
        })}
      </div>

      {/* Footer Actions */}
      <div className="p-4 border-t border-gray-700/50 space-y-3">
        {/* Quick Actions */}
        <div className="grid grid-cols-2 gap-2">
          <button
            onClick={() => goToStep('mission')}
            className="text-xs px-3 py-2 bg-navy-medium hover:bg-navy-light text-text-secondary hover:text-text-primary rounded transition-colors"
          >
            Start Over
          </button>
          <button
            onClick={() => {
              // Jump to first incomplete step
              const firstIncomplete = WIZARD_STEPS.find(step => !completedSteps.has(step.key));
              if (firstIncomplete) goToStep(firstIncomplete.key);
            }}
            className="text-xs px-3 py-2 bg-blue-electric/20 hover:bg-blue-electric/30 text-blue-electric rounded transition-colors"
          >
            Continue
          </button>
        </div>

        {/* Status Summary */}
        <div className="text-xs text-text-tertiary">
          {completedSteps.size === WIZARD_STEPS.length ? (
            <span className="text-green-400 font-medium">✓ Ready to deploy</span>
          ) : (
            <span>
              {WIZARD_STEPS.length - completedSteps.size} step{WIZARD_STEPS.length - completedSteps.size !== 1 ? 's' : ''} remaining
            </span>
          )}
        </div>
      </div>
    </div>
  );
};
