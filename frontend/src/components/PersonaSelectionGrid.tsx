/**
 * MYCELIS Platform - Persona Selection Grid Component
 * Grid for selecting agent personas with visual feedback
 */

import React from 'react';
import { Loader2 } from 'lucide-react';
import { AgentPersona } from '../services/agentPersonas';

interface PersonaSelectionGridProps {
  personas: AgentPersona[];
  selectedPersonas: string[];
  isLoading: boolean;
  error: string | null;
  onPersonaToggle: (personaId: string) => void;
  onRetry: () => void;
}

export const PersonaSelectionGrid: React.FC<PersonaSelectionGridProps> = ({
  personas,
  selectedPersonas,
  isLoading,
  error,
  onPersonaToggle,
  onRetry,
}) => {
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

  if (error) {
    return (
      <div style={{
        padding: '1rem',
        backgroundColor: '#ef4444',
        color: 'white',
        borderRadius: '0.375rem',
        marginBottom: '1rem',
        fontSize: '0.875rem'
      }}>
        {error}
        <button
          type="button"
          onClick={onRetry}
          style={{
            marginLeft: '0.5rem',
            padding: '0.25rem 0.5rem',
            backgroundColor: 'rgba(255,255,255,0.2)',
            border: 'none',
            borderRadius: '0.25rem',
            color: 'white',
            cursor: 'pointer',
            fontSize: '0.75rem'
          }}
        >
          Retry
        </button>
      </div>
    );
  }

  if (isLoading) {
    return (
      <div style={{
        padding: '2rem',
        textAlign: 'center',
        color: '#8FA8CC',
        backgroundColor: '#0D1A2E',
        borderRadius: '0.5rem',
        border: '1px solid rgba(0, 191, 255, 0.3)'
      }}>
        <Loader2 size={24} style={{ animation: 'spin 1s linear infinite', marginBottom: '0.5rem' }} />
        Loading available personas...
      </div>
    );
  }

  if (personas.length === 0) {
    return (
      <div style={{
        padding: '2rem',
        textAlign: 'center',
        color: '#8FA8CC',
        backgroundColor: '#0D1A2E',
        borderRadius: '0.5rem',
        border: '1px solid rgba(0, 191, 255, 0.3)'
      }}>
        <div style={{ marginBottom: '0.5rem' }}>No active agent personas found</div>
        <div style={{ fontSize: '0.875rem' }}>
          Create some agent personas first to compose your team
        </div>
      </div>
    );
  }

  return (
    <div style={{
      display: 'grid',
      gridTemplateColumns: 'repeat(auto-fill, minmax(300px, 1fr))',
      gap: '1rem',
      maxHeight: '400px',
      overflowY: 'auto',
      padding: '1rem',
      backgroundColor: '#0D1A2E',
      borderRadius: '0.5rem',
      border: '1px solid rgba(0, 191, 255, 0.3)'
    }}>
      {personas.map(persona => (
        <div
          key={persona.persona_id}
          onClick={() => onPersonaToggle(persona.persona_id)}
          style={{
            padding: '1rem',
            backgroundColor: selectedPersonas.includes(persona.persona_id) 
              ? 'rgba(0, 191, 255, 0.2)' 
              : 'rgba(26, 43, 71, 0.5)',
            border: selectedPersonas.includes(persona.persona_id)
              ? '2px solid #00BFFF'
              : '1px solid #374151',
            borderRadius: '0.375rem',
            cursor: 'pointer',
            transition: 'all 0.2s'
          }}
        >
          <div style={{
            display: 'flex',
            justifyContent: 'space-between',
            alignItems: 'flex-start',
            marginBottom: '0.5rem'
          }}>
            <div style={{
              fontSize: '1rem',
              fontWeight: '500',
              color: 'white'
            }}>
              {persona.name}
            </div>
            {selectedPersonas.includes(persona.persona_id) && (
              <div style={{
                width: '1.5rem',
                height: '1.5rem',
                backgroundColor: '#00BFFF',
                borderRadius: '50%',
                display: 'flex',
                alignItems: 'center',
                justifyContent: 'center',
                color: 'white',
                fontSize: '0.75rem',
                fontWeight: 'bold'
              }}>
                ✓
              </div>
            )}
          </div>

          {persona.category && (
            <div style={{ marginBottom: '0.5rem' }}>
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
            </div>
          )}

          <div style={{
            fontSize: '0.875rem',
            color: '#8FA8CC',
            marginBottom: '0.5rem',
            overflow: 'hidden',
            textOverflow: 'ellipsis',
            display: '-webkit-box',
            WebkitLineClamp: 2,
            WebkitBoxOrient: 'vertical'
          }}>
            {persona.description || 'No description provided'}
          </div>

          <div style={{
            fontSize: '0.75rem',
            color: '#6b7280'
          }}>
            {persona.default_provider}/{persona.default_model}
          </div>
        </div>
      ))}
    </div>
  );
};