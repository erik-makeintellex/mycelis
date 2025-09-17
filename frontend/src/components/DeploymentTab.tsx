/**
 * Deployment tab component for Executive Brief team deployment.
 *
 * Provides the interface for deploying AI agent teams with comprehensive
 * error handling and user feedback. Features a clean card-based layout
 * with error display and loading states during deployment operations.
 *
 * @param onSubmit - Callback function to handle team deployment submission
 * @param isLoading - Loading state during deployment
 * @param deploymentError - Error message to display if deployment fails
 * @returns {JSX.Element} Deployment tab with form and error handling
 */

import React from 'react';
import { TeamDeploymentForm } from './TeamDeploymentForm';

interface DeploymentTabProps {
  onSubmit: (data: any) => Promise<void>;
  isLoading: boolean;
  deploymentError: string | null;
}

export const DeploymentTab: React.FC<DeploymentTabProps> = ({
  onSubmit,
  isLoading,
  deploymentError
}) => {
  return (
    <div
      style={{
        backgroundColor: '#0D1A2E',
        borderRadius: '0.5rem',
        padding: '2rem',
        boxShadow: '0 10px 15px -3px rgba(0, 0, 0, 0.1), 0 4px 6px -2px rgba(0, 0, 0, 0.05)'
      }}
    >
      <h2 style={{
        fontSize: '1.75rem',
        fontWeight: '600',
        color: 'white',
        marginBottom: '1.5rem'
      }}>
        Deploy Executive Briefing Team
      </h2>

      {/* Error Display */}
      {deploymentError && (
        <div style={{
          backgroundColor: 'rgba(239, 68, 68, 0.1)',
          border: '1px solid rgba(239, 68, 68, 0.3)',
          borderRadius: '0.5rem',
          padding: '1rem',
          marginBottom: '1.5rem'
        }}>
          <div style={{
            display: 'flex',
            alignItems: 'center',
            gap: '0.5rem'
          }}>
            <div style={{
              width: '1.25rem',
              height: '1.25rem',
              borderRadius: '50%',
              backgroundColor: 'rgba(239, 68, 68, 0.2)',
              display: 'flex',
              alignItems: 'center',
              justifyContent: 'center'
            }}>
              <span style={{ color: '#f87171', fontSize: '0.875rem' }}>!</span>
            </div>
            <div>
              <h3 style={{
                color: '#f87171',
                fontSize: '1rem',
                fontWeight: '600',
                margin: 0
              }}>
                Deployment Failed
              </h3>
              <p style={{
                color: '#fca5a5',
                fontSize: '0.875rem',
                margin: '0.25rem 0 0'
              }}>
                {deploymentError}
              </p>
            </div>
          </div>
        </div>
      )}

      <TeamDeploymentForm
        onSubmit={onSubmit}
        isLoading={isLoading}
      />
    </div>
  );
};