/**
 * Deploy tab content for Executive Brief.
 *
 * Provides the team deployment interface with configuration form and error
 * handling. Includes comprehensive error display with MakeIntellex design
 * system styling and proper visual hierarchy.
 *
 * @param onSubmit - Callback function for team deployment
 * @param isLoading - Loading state from deployment mutation
 * @param error - Error message to display if deployment fails
 * @returns {JSX.Element} Deploy tab interface with form and error handling
 */

import React from 'react';
import { TeamDeploymentForm } from './TeamDeploymentForm';

interface DeployTabProps {
  onSubmit: (data: any) => Promise<void>;
  isLoading: boolean;
  error: string | null;
}

export const DeployTab: React.FC<DeployTabProps> = ({
  onSubmit,
  isLoading,
  error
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
      {error && (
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
              <h3 style={{ color: '#f87171', fontSize: '1rem', fontWeight: '600', margin: 0 }}>
                Deployment Failed
              </h3>
              <p style={{ color: '#fca5a5', fontSize: '0.875rem', margin: '0.25rem 0 0' }}>
                {error}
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