/**
 * Deploy section component for team deployment form.
 *
 * Provides the team deployment interface using the TeamDeploymentForm
 * component with proper styling and layout for the executive brief workflow.
 * Handles team deployment submission with loading states.
 *
 * @param onSubmit - Callback when team deployment form is submitted
 * @param isLoading - Whether deployment is in progress
 * @returns {JSX.Element} Team deployment form section
 */

import React from 'react';
import { TeamDeploymentForm } from '../TeamDeploymentForm';

interface DeploySectionProps {
  onSubmit: (data: any) => Promise<void>;
  isLoading: boolean;
}

export const DeploySection: React.FC<DeploySectionProps> = ({
  onSubmit,
  isLoading
}) => {
  return (
    <div className="card">
      <h2 className="text-xl font-semibold text-primary mb-6">Deploy Executive Briefing Team</h2>
      <TeamDeploymentForm
        onSubmit={onSubmit}
        isLoading={isLoading}
      />
    </div>
  );
};