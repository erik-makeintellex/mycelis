/**
 * StatusCard Component - Displays individual component health status
 * Part of the MYCELIS System Health Monitor
 */

import React from 'react';
import { CheckCircleIcon, XCircleIcon, ClockIcon } from '@heroicons/react/24/outline';

interface ComponentStatus {
  name: string;
  status: 'healthy' | 'degraded' | 'unhealthy' | 'unavailable';
  response_time_ms: number;
  details: Record<string, any>;
  error: string;
}

interface StatusCardProps {
  component: ComponentStatus;
}

export const StatusCard: React.FC<StatusCardProps> = ({ component }) => {
  const getStatusBadge = (status: string) => {
    const baseStyle = {
      display: 'inline-flex',
      alignItems: 'center',
      gap: '0.375rem',
      padding: '0.25rem 0.75rem',
      borderRadius: '9999px',
      fontSize: '0.875rem',
      fontWeight: '500',
    };

    switch (status) {
      case 'healthy':
        return (
          <span style={{ 
            ...baseStyle, 
            backgroundColor: '#dcfce7', 
            color: '#166534' 
          }}>
            <CheckCircleIcon className="w-4 h-4" style={{ width: '16px', height: '16px', minWidth: '16px', minHeight: '16px' }} />
            Healthy
          </span>
        );
      case 'degraded':
        return (
          <span style={{ 
            ...baseStyle, 
            backgroundColor: '#fef3c7', 
            color: '#92400e' 
          }}>
            <ClockIcon className="w-4 h-4" style={{ width: '16px', height: '16px', minWidth: '16px', minHeight: '16px' }} />
            Degraded
          </span>
        );
      case 'unavailable':
        return (
          <span style={{ 
            ...baseStyle, 
            backgroundColor: '#e5e7eb', 
            color: '#374151' 
          }}>
            <ClockIcon className="w-4 h-4" style={{ width: '16px', height: '16px', minWidth: '16px', minHeight: '16px' }} />
            Unavailable
          </span>
        );
      default:
        return (
          <span style={{ 
            ...baseStyle, 
            backgroundColor: '#fee2e2', 
            color: '#dc2626' 
          }}>
            <XCircleIcon className="w-4 h-4" style={{ width: '16px', height: '16px', minWidth: '16px', minHeight: '16px' }} />
            Unhealthy
          </span>
        );
    }
  };

  const formatComponentName = (name: string) => {
    // If the name is already formatted (contains spaces), return as-is
    if (name.includes(' ')) {
      return name;
    }
    return name
      .split('_')
      .map(word => word.charAt(0).toUpperCase() + word.slice(1))
      .join(' ');
  };

  return (
    <div>
      {/* Component Name */}
      <div style={{ 
        display: 'flex', 
        justifyContent: 'space-between', 
        alignItems: 'center', 
        marginBottom: '1rem' 
      }}>
        <h3 style={{ 
          fontSize: '1.125rem', 
          fontWeight: '600', 
          color: '#FFFFFF', 
          margin: 0 
        }}>
          {formatComponentName(component.name)}
        </h3>
        {getStatusBadge(component.status)}
      </div>

      {/* Response Time */}
      <div style={{ marginBottom: '0.75rem' }}>
        <p style={{ 
          fontSize: '0.875rem', 
          color: '#8FA8CC', 
          margin: 0 
        }}>
          Response Time: <span style={{ 
            color: '#00BFFF', 
            fontWeight: '500' 
          }}>{component.response_time_ms}ms</span>
        </p>
      </div>

      {/* Error Message */}
      {component.error && (
        <div style={{ marginBottom: '0.75rem' }}>
          <p style={{ 
            fontSize: '0.875rem', 
            color: '#ef4444', 
            backgroundColor: '#1f2937',
            padding: '0.5rem',
            borderRadius: '0.375rem',
            margin: 0
          }}>
            {component.error}
          </p>
        </div>
      )}

      {/* Component Details */}
      {Object.keys(component.details).length > 0 && (
        <div style={{ 
          backgroundColor: '#0D1A2E', 
          borderRadius: '0.5rem', 
          padding: '0.75rem' 
        }}>
          <h4 style={{ 
            fontSize: '1rem', 
            fontWeight: '500', 
            color: '#8FA8CC', 
            marginTop: 0, 
            marginBottom: '0.75rem' 
          }}>
            Details
          </h4>
          {Object.entries(component.details).map(([key, value]) => {
            // Handle arrays specially (like models_available)
            if (Array.isArray(value)) {
              if (value.length === 0) return null;
              return (
                <div key={key} style={{ marginBottom: '0.5rem' }}>
                  <span style={{ color: '#8FA8CC', fontSize: '0.875rem' }}>
                    {key.replace(/_/g, ' ')}: 
                  </span>
                  <span style={{ color: '#00BFFF', fontSize: '0.875rem', marginLeft: '0.5rem' }}>
                    {value.length} items
                  </span>
                </div>
              );
            }
            
            // Skip complex objects except for specific status fields
            if (typeof value === 'object' && value !== null) {
              return null;
            }

            // Fix AI service status display
            let displayValue = String(value);
            let displayKey = key.replace(/_/g, ' ');

            // Handle AI service status display
            if (key === 'local_ai_status') {
              displayKey = 'Local AI';
              if (value === 'unavailable') {
                displayValue = 'Not Running';
              } else if (value === 'healthy') {
                displayValue = 'Connected';
              }
            }
            if (key === 'ollama_status') {
              displayKey = 'Ollama';
              if (value === 'healthy') {
                displayValue = 'Connected';
              } else if (value === 'unavailable') {
                displayValue = 'Not Running';
              }
            }
            if (key === 'status_note') {
              displayKey = 'Status';
            }

            return (
              <div key={key} style={{ marginBottom: '0.5rem' }}>
                <span style={{ color: '#8FA8CC', fontSize: '0.875rem' }}>
                  {displayKey}:
                </span>
                <span style={{ 
                  color: key.includes('status') && value === 'unavailable' ? '#ef4444' : '#00BFFF', 
                  fontSize: '0.875rem', 
                  marginLeft: '0.5rem' 
                }}>
                  {displayValue}
                </span>
              </div>
            );
          })}
        </div>
      )}
    </div>
  );
};