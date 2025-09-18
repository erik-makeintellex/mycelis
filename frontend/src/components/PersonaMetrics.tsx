/**
 * MYCELIS Platform - Persona Metrics Component
 * Displays performance metrics for agent personas
 */

import React from 'react';
import { ChartBarIcon, ClockIcon } from '@heroicons/react/24/outline';
import { PersonaPerformanceMetrics } from '../services/agentPersonas';

interface PersonaMetricsProps {
  metrics: PersonaPerformanceMetrics | null;
  isLoading: boolean;
}

export const PersonaMetrics: React.FC<PersonaMetricsProps> = ({
  metrics,
  isLoading,
}) => {
  const formatDuration = (seconds: number): string => {
    if (seconds < 60) return `${seconds.toFixed(1)}s`;
    if (seconds < 3600) return `${(seconds / 60).toFixed(1)}m`;
    return `${(seconds / 3600).toFixed(1)}h`;
  };

  return (
    <div style={{ marginBottom: '1.5rem' }}>
      <h3 style={{
        fontSize: '1rem',
        fontWeight: '600',
        color: 'white',
        marginBottom: '0.75rem',
        display: 'flex',
        alignItems: 'center',
        gap: '0.5rem'
      }}>
        <ChartBarIcon className="w-4 h-4" style={{ width: '16px', height: '16px', minWidth: '16px', minHeight: '16px' }} />
        Performance Metrics
      </h3>

      {isLoading ? (
        <div style={{
          padding: '2rem',
          backgroundColor: '#0B1426',
          borderRadius: '0.375rem',
          border: '1px solid #374151',
          textAlign: 'center',
          color: '#8FA8CC'
        }}>
          <ClockIcon className="w-4 h-4 mx-auto mb-2" style={{ width: '16px', height: '16px', minWidth: '16px', minHeight: '16px' }} />
          Loading metrics...
        </div>
      ) : metrics ? (
        <div style={{
          display: 'grid',
          gridTemplateColumns: 'repeat(auto-fit, minmax(150px, 1fr))',
          gap: '1rem',
          padding: '1rem',
          backgroundColor: '#0B1426',
          borderRadius: '0.375rem',
          border: '1px solid #374151'
        }}>
          <div style={{ textAlign: 'center' }}>
            <div style={{ fontSize: '1.5rem', fontWeight: 'bold', color: '#00BFFF' }}>
              {metrics.total_executions}
            </div>
            <div style={{ fontSize: '0.75rem', color: '#8FA8CC' }}>
              Total Executions
            </div>
          </div>
          <div style={{ textAlign: 'center' }}>
            <div style={{ fontSize: '1.5rem', fontWeight: 'bold', color: '#22c55e' }}>
              {(metrics.success_rate * 100).toFixed(1)}%
            </div>
            <div style={{ fontSize: '0.75rem', color: '#8FA8CC' }}>
              Success Rate
            </div>
          </div>
          <div style={{ textAlign: 'center' }}>
            <div style={{ fontSize: '1.5rem', fontWeight: 'bold', color: '#f59e0b' }}>
              {formatDuration(metrics.average_execution_time)}
            </div>
            <div style={{ fontSize: '0.75rem', color: '#8FA8CC' }}>
              Avg Time
            </div>
          </div>
          <div style={{ textAlign: 'center' }}>
            <div style={{ fontSize: '1.5rem', fontWeight: 'bold', color: '#8b5cf6' }}>
              {metrics.total_tokens_used.toLocaleString()}
            </div>
            <div style={{ fontSize: '0.75rem', color: '#8FA8CC' }}>
              Tokens Used
            </div>
          </div>
        </div>
      ) : (
        <div style={{
          padding: '2rem',
          backgroundColor: '#0B1426',
          borderRadius: '0.375rem',
          border: '1px solid #374151',
          textAlign: 'center',
          color: '#6b7280'
        }}>
          No performance data available yet
        </div>
      )}
    </div>
  );
};