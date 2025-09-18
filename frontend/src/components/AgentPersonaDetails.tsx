/**
 * MYCELIS Platform - Agent Persona Details Component
 * Modal for viewing detailed persona information and performance metrics
 */

import React, { useState, useEffect } from 'react';
import { 
  XMarkIcon, 
  PencilIcon, 
  CheckCircleIcon, 
  XCircleIcon
} from '@heroicons/react/24/outline';
import { 
  AgentPersona, 
  PersonaPerformanceMetrics,
  agentPersonasApi 
} from '../services/agentPersonas';
import { PersonaMetrics } from './PersonaMetrics';
import { PersonaConfigInfo } from './PersonaConfigInfo';

interface AgentPersonaDetailsProps {
  persona: AgentPersona;
  onClose: () => void;
  onEdit: () => void;
}

export const AgentPersonaDetails: React.FC<AgentPersonaDetailsProps> = ({
  persona,
  onClose,
  onEdit,
}) => {
  const [metrics, setMetrics] = useState<PersonaPerformanceMetrics | null>(null);
  const [isLoadingMetrics, setIsLoadingMetrics] = useState(true);

  useEffect(() => {
    loadPerformanceMetrics();
  }, [persona.persona_id]);

  const loadPerformanceMetrics = async () => {
    try {
      setIsLoadingMetrics(true);
      const metricsData = await agentPersonasApi.getPersonaPerformance(persona.persona_id);
      setMetrics(metricsData);
    } catch (error) {
      console.error('Error loading performance metrics:', error);
      // Don't show error for metrics, just show N/A
    } finally {
      setIsLoadingMetrics(false);
    }
  };

  const formatDate = (dateString: string): string => {
    return new Date(dateString).toLocaleString('en-US', {
      year: 'numeric',
      month: 'short',
      day: 'numeric',
      hour: '2-digit',
      minute: '2-digit',
    });
  };

  const getCategoryColor = (category?: string): string => {
    const colors: Record<string, string> = {
      financial: '#10b981',
      research: '#3b82f6',
      writing: '#8b5cf6',
      analysis: '#f59e0b',
      creative: '#ec4899',
      technical: '#6b7280',
    };
    return colors[category || ''] || '#6b7280';
  };

  // Modal backdrop click handler
  const handleBackdropClick = (e: React.MouseEvent) => {
    if (e.target === e.currentTarget) {
      onClose();
    }
  };

  return (
    <div 
      style={{
        position: 'fixed',
        inset: 0,
        backgroundColor: 'rgba(0, 0, 0, 0.75)',
        display: 'flex',
        alignItems: 'center',
        justifyContent: 'center',
        zIndex: 50,
        padding: '1rem'
      }}
      onClick={handleBackdropClick}
    >
      <div style={{
        backgroundColor: '#1A2B47',
        borderRadius: '0.5rem',
        width: '100%',
        maxWidth: '800px',
        maxHeight: '90vh',
        overflow: 'auto',
        border: '1px solid #374151'
      }}>
        {/* Header */}
        <div style={{
          display: 'flex',
          alignItems: 'center',
          justifyContent: 'space-between',
          padding: '1.5rem',
          borderBottom: '1px solid #374151'
        }}>
          <div style={{ display: 'flex', alignItems: 'center', gap: '1rem' }}>
            <div>
              <h2 style={{
                fontSize: '1.5rem',
                fontWeight: 'bold',
                color: 'white',
                margin: 0,
                marginBottom: '0.25rem'
              }}>
                {persona.name}
              </h2>
              <div style={{ display: 'flex', alignItems: 'center', gap: '1rem' }}>
                {persona.category && (
                  <span style={{
                    display: 'inline-block',
                    padding: '0.25rem 0.5rem',
                    backgroundColor: getCategoryColor(persona.category) + '20',
                    color: getCategoryColor(persona.category),
                    borderRadius: '0.25rem',
                    fontSize: '0.75rem',
                    fontWeight: '500',
                    textTransform: 'capitalize'
                  }}>
                    {persona.category}
                  </span>
                )}
                <div style={{ display: 'flex', alignItems: 'center', gap: '0.25rem' }}>
                  {persona.is_active ? (
                    <CheckCircleIcon className="w-4 h-4" style={{ color: '#22c55e', width: '16px', height: '16px', minWidth: '16px', minHeight: '16px' }} />
                  ) : (
                    <XCircleIcon className="w-4 h-4" style={{ color: '#6b7280', width: '16px', height: '16px', minWidth: '16px', minHeight: '16px' }} />
                  )}
                  <span style={{ 
                    color: persona.is_active ? '#22c55e' : '#6b7280', 
                    fontSize: '0.875rem' 
                  }}>
                    {persona.is_active ? 'Active' : 'Inactive'}
                  </span>
                </div>
              </div>
            </div>
          </div>

          <div style={{ display: 'flex', gap: '0.5rem' }}>
            <button
              onClick={onEdit}
              style={{
                display: 'flex',
                alignItems: 'center',
                gap: '0.5rem',
                padding: '0.5rem 1rem',
                backgroundColor: '#00BFFF',
                color: 'white',
                border: 'none',
                borderRadius: '0.375rem',
                fontSize: '0.875rem',
                cursor: 'pointer'
              }}
            >
              <PencilIcon className="w-4 h-4" style={{ width: '16px', height: '16px', minWidth: '16px', minHeight: '16px' }} />
              Edit
            </button>
            <button
              onClick={onClose}
              style={{
                padding: '0.5rem',
                backgroundColor: 'transparent',
                border: 'none',
                color: '#8FA8CC',
                cursor: 'pointer',
                borderRadius: '0.25rem'
              }}
            >
              <XMarkIcon className="w-5 h-5" style={{ width: '20px', height: '20px', minWidth: '20px', minHeight: '20px' }} />
            </button>
          </div>
        </div>

        {/* Content */}
        <div style={{ padding: '1.5rem' }}>
          {/* Description */}
          {persona.description && (
            <div style={{ marginBottom: '1.5rem' }}>
              <h3 style={{
                fontSize: '1rem',
                fontWeight: '600',
                color: 'white',
                marginBottom: '0.5rem'
              }}>
                Description
              </h3>
              <p style={{
                color: '#8FA8CC',
                fontSize: '0.875rem',
                lineHeight: '1.5',
                margin: 0
              }}>
                {persona.description}
              </p>
            </div>
          )}

          {/* System Prompt */}
          <div style={{ marginBottom: '1.5rem' }}>
            <h3 style={{
              fontSize: '1rem',
              fontWeight: '600',
              color: 'white',
              marginBottom: '0.5rem'
            }}>
              System Prompt
            </h3>
            <div style={{
              padding: '1rem',
              backgroundColor: '#0B1426',
              borderRadius: '0.375rem',
              border: '1px solid #374151'
            }}>
              <pre style={{
                color: '#8FA8CC',
                fontSize: '0.875rem',
                lineHeight: '1.5',
                margin: 0,
                whiteSpace: 'pre-wrap',
                fontFamily: 'inherit'
              }}>
                {persona.system_prompt}
              </pre>
            </div>
          </div>

          {/* Configuration */}
          <PersonaConfigInfo
            defaultProvider={persona.default_provider}
            defaultModel={persona.default_model}
            allowedTools={persona.allowed_tools}
          />

          {/* Performance Metrics */}
          <PersonaMetrics
            metrics={metrics}
            isLoading={isLoadingMetrics}
          />

          {/* Metadata */}
          <div style={{ 
            display: 'grid', 
            gridTemplateColumns: '1fr 1fr', 
            gap: '1rem',
            fontSize: '0.875rem',
            color: '#8FA8CC'
          }}>
            <div>
              <strong>Created:</strong> {formatDate(persona.created_at)}
            </div>
            <div>
              <strong>Updated:</strong> {formatDate(persona.updated_at)}
            </div>
          </div>
        </div>
      </div>
    </div>
  );
};