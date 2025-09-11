/**
 * MYCELIS Platform - Selected Personas Summary Component
 * Shows selected personas with ability to remove them
 */

import React from 'react';
import { XCircleIcon } from 'lucide-react';
import { AgentPersona } from '../services/agentPersonas';

interface SelectedPersonasSummaryProps {
  selectedPersonas: AgentPersona[];
  onRemovePersona: (personaId: string) => void;
}

export const SelectedPersonasSummary: React.FC<SelectedPersonasSummaryProps> = ({
  selectedPersonas,
  onRemovePersona,
}) => {
  if (selectedPersonas.length === 0) {
    return null;
  }

  return (
    <div style={{
      backgroundColor: 'rgba(13, 26, 46, 0.5)',
      borderRadius: '0.5rem',
      padding: '1rem'
    }}>
      <h4 style={{
        fontSize: '1rem',
        fontWeight: '500',
        color: 'white',
        marginBottom: '0.75rem'
      }}>
        Selected Team Members ({selectedPersonas.length})
      </h4>
      <div style={{
        display: 'flex',
        flexWrap: 'wrap',
        gap: '0.5rem'
      }}>
        {selectedPersonas.map(persona => (
          <span
            key={persona.persona_id}
            style={{
              display: 'flex',
              alignItems: 'center',
              gap: '0.25rem',
              padding: '0.5rem 0.75rem',
              backgroundColor: '#374151',
              color: 'white',
              borderRadius: '0.25rem',
              fontSize: '0.875rem'
            }}
          >
            {persona.name}
            <button
              type="button"
              onClick={(e) => {
                e.stopPropagation();
                onRemovePersona(persona.persona_id);
              }}
              style={{
                backgroundColor: 'transparent',
                border: 'none',
                color: '#ef4444',
                cursor: 'pointer',
                padding: 0,
                marginLeft: '0.25rem'
              }}
            >
              <XCircleIcon size={16} />
            </button>
          </span>
        ))}
      </div>
    </div>
  );
};