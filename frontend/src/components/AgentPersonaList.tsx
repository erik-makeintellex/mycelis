/**
 * MYCELIS Platform - Agent Persona List Component
 * Table view of agent personas with actions and status indicators
 */

import React from 'react';
import { 
  EyeIcon, 
  PencilIcon, 
  TrashIcon, 
  CheckCircleIcon, 
  XCircleIcon,
  ClockIcon 
} from '@heroicons/react/24/outline';
import { AgentPersona } from '../services/agentPersonas';

interface AgentPersonaListProps {
  personas: AgentPersona[];
  isLoading: boolean;
  onEdit: (persona: AgentPersona) => void;
  onView: (persona: AgentPersona) => void;
  onDelete: (persona: AgentPersona) => void;
}

export const AgentPersonaList: React.FC<AgentPersonaListProps> = ({
  personas,
  isLoading,
  onEdit,
  onView,
  onDelete,
}) => {
  const formatDate = (dateString: string): string => {
    return new Date(dateString).toLocaleDateString('en-US', {
      year: 'numeric',
      month: 'short',
      day: 'numeric',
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

  if (isLoading) {
    return (
      <div style={{
        display: 'flex',
        justifyContent: 'center',
        alignItems: 'center',
        height: '300px',
        color: '#8FA8CC'
      }}>
        <ClockIcon className="w-5 h-5 mr-2" style={{ width: '20px', height: '20px', minWidth: '20px', minHeight: '20px' }} />
        Loading personas...
      </div>
    );
  }

  if (personas.length === 0) {
    return (
      <div style={{
        textAlign: 'center',
        padding: '3rem',
        backgroundColor: '#1A2B47',
        borderRadius: '0.5rem',
        color: '#8FA8CC'
      }}>
        <div style={{ fontSize: '1.125rem', marginBottom: '0.5rem' }}>
          No agent personas found
        </div>
        <div style={{ fontSize: '0.875rem' }}>
          Create your first persona to get started with AI team composition
        </div>
      </div>
    );
  }

  return (
    <div style={{
      backgroundColor: '#1A2B47',
      borderRadius: '0.5rem',
      overflow: 'hidden',
      border: '1px solid #374151'
    }}>
      {/* Table Header */}
      <div style={{
        display: 'grid',
        gridTemplateColumns: '2fr 1fr 1fr 1fr 120px',
        padding: '1rem',
        backgroundColor: '#0B1426',
        borderBottom: '1px solid #374151',
        fontSize: '0.875rem',
        fontWeight: '600',
        color: '#8FA8CC'
      }}>
        <div>Name & Description</div>
        <div>Category</div>
        <div>Status</div>
        <div>Created</div>
        <div>Actions</div>
      </div>

      {/* Table Body */}
      <div>
        {personas.map((persona) => (
          <div
            key={persona.persona_id}
            style={{
              display: 'grid',
              gridTemplateColumns: '2fr 1fr 1fr 1fr 120px',
              padding: '1rem',
              borderBottom: '1px solid #374151',
              transition: 'background-color 0.2s',
              cursor: 'pointer'
            }}
            onMouseOver={(e) => {
              e.currentTarget.style.backgroundColor = '#0B1426';
            }}
            onMouseOut={(e) => {
              e.currentTarget.style.backgroundColor = 'transparent';
            }}
            onClick={() => onView(persona)}
          >
            {/* Name & Description */}
            <div>
              <div style={{
                fontSize: '1rem',
                fontWeight: '500',
                color: 'white',
                marginBottom: '0.25rem'
              }}>
                {persona.name}
              </div>
              <div style={{
                fontSize: '0.875rem',
                color: '#8FA8CC',
                overflow: 'hidden',
                textOverflow: 'ellipsis',
                whiteSpace: 'nowrap',
                maxWidth: '300px'
              }}>
                {persona.description || 'No description provided'}
              </div>
              <div style={{
                fontSize: '0.75rem',
                color: '#6b7280',
                marginTop: '0.25rem'
              }}>
                {persona.default_provider}/{persona.default_model}
              </div>
            </div>

            {/* Category */}
            <div>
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
            </div>

            {/* Status */}
            <div style={{ display: 'flex', alignItems: 'center', gap: '0.5rem' }}>
              {persona.is_active ? (
                <>
                  <CheckCircleIcon className="w-4 h-4" style={{ color: '#22c55e', width: '16px', height: '16px', minWidth: '16px', minHeight: '16px' }} />
                  <span style={{ color: '#22c55e', fontSize: '0.875rem' }}>Active</span>
                </>
              ) : (
                <>
                  <XCircleIcon className="w-4 h-4" style={{ color: '#6b7280', width: '16px', height: '16px', minWidth: '16px', minHeight: '16px' }} />
                  <span style={{ color: '#6b7280', fontSize: '0.875rem' }}>Inactive</span>
                </>
              )}
            </div>

            {/* Created Date */}
            <div style={{ color: '#8FA8CC', fontSize: '0.875rem' }}>
              {formatDate(persona.created_at)}
            </div>

            {/* Actions */}
            <div 
              style={{ display: 'flex', gap: '0.5rem' }}
              onClick={(e) => e.stopPropagation()}
            >
              <button
                onClick={() => onView(persona)}
                style={{
                  padding: '0.25rem',
                  backgroundColor: 'transparent',
                  border: 'none',
                  borderRadius: '0.25rem',
                  color: '#8FA8CC',
                  cursor: 'pointer',
                  transition: 'all 0.2s'
                }}
                onMouseOver={(e) => {
                  e.currentTarget.style.backgroundColor = '#374151';
                  e.currentTarget.style.color = 'white';
                }}
                onMouseOut={(e) => {
                  e.currentTarget.style.backgroundColor = 'transparent';
                  e.currentTarget.style.color = '#8FA8CC';
                }}
                title="View Details"
              >
                <EyeIcon className="w-4 h-4" style={{ width: '16px', height: '16px', minWidth: '16px', minHeight: '16px' }} />
              </button>

              <button
                onClick={() => onEdit(persona)}
                style={{
                  padding: '0.25rem',
                  backgroundColor: 'transparent',
                  border: 'none',
                  borderRadius: '0.25rem',
                  color: '#8FA8CC',
                  cursor: 'pointer',
                  transition: 'all 0.2s'
                }}
                onMouseOver={(e) => {
                  e.currentTarget.style.backgroundColor = '#374151';
                  e.currentTarget.style.color = 'white';
                }}
                onMouseOut={(e) => {
                  e.currentTarget.style.backgroundColor = 'transparent';
                  e.currentTarget.style.color = '#8FA8CC';
                }}
                title="Edit Persona"
              >
                <PencilIcon className="w-4 h-4" style={{ width: '16px', height: '16px', minWidth: '16px', minHeight: '16px' }} />
              </button>

              <button
                onClick={() => onDelete(persona)}
                style={{
                  padding: '0.25rem',
                  backgroundColor: 'transparent',
                  border: 'none',
                  borderRadius: '0.25rem',
                  color: '#8FA8CC',
                  cursor: 'pointer',
                  transition: 'all 0.2s'
                }}
                onMouseOver={(e) => {
                  e.currentTarget.style.backgroundColor = '#374151';
                  e.currentTarget.style.color = '#ef4444';
                }}
                onMouseOut={(e) => {
                  e.currentTarget.style.backgroundColor = 'transparent';
                  e.currentTarget.style.color = '#8FA8CC';
                }}
                title="Delete Persona"
              >
                <TrashIcon className="w-4 h-4" style={{ width: '16px', height: '16px', minWidth: '16px', minHeight: '16px' }} />
              </button>
            </div>
          </div>
        ))}
      </div>
    </div>
  );
};