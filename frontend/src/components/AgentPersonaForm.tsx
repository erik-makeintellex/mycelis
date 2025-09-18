/**
 * MYCELIS Platform - Agent Persona Form Component
 * Modal form for creating and editing agent personas
 */

import React, { useState } from 'react';
import { XMarkIcon } from '@heroicons/react/24/outline';
import { 
  AgentPersona, 
  CreateAgentPersonaRequest, 
  UpdateAgentPersonaRequest,
  agentPersonasApi 
} from '../services/agentPersonas';
import { PersonaFormFields } from './PersonaFormFields';
import { ToolsManager } from './ToolsManager';

interface AgentPersonaFormProps {
  persona?: AgentPersona | null;
  onSubmit: () => void;
  onCancel: () => void;
}

export const AgentPersonaForm: React.FC<AgentPersonaFormProps> = ({
  persona,
  onSubmit,
  onCancel,
}) => {
  const isEdit = !!persona;
  const [isLoading, setIsLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  
  // Form state
  const [formData, setFormData] = useState({
    name: persona?.name || '',
    system_prompt: persona?.system_prompt || '',
    allowed_tools: persona?.allowed_tools || [],
    default_provider: persona?.default_provider || 'ollama',
    default_model: persona?.default_model || 'llama3.1:latest',
    category: persona?.category || '',
    description: persona?.description || '',
    is_active: persona?.is_active ?? true,
  });

  const handleInputChange = (field: string, value: any) => {
    setFormData(prev => ({
      ...prev,
      [field]: value
    }));
  };

  const handleToolsChange = (tools: string[]) => {
    setFormData(prev => ({
      ...prev,
      allowed_tools: tools
    }));
  };

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setIsLoading(true);
    setError(null);

    try {
      if (isEdit && persona) {
        const updateRequest: UpdateAgentPersonaRequest = {
          name: formData.name,
          system_prompt: formData.system_prompt,
          allowed_tools: formData.allowed_tools,
          default_provider: formData.default_provider,
          default_model: formData.default_model,
          category: formData.category || undefined,
          description: formData.description || undefined,
          is_active: formData.is_active,
        };
        await agentPersonasApi.updatePersona(persona.persona_id, updateRequest);
      } else {
        const createRequest: CreateAgentPersonaRequest = {
          name: formData.name,
          system_prompt: formData.system_prompt,
          allowed_tools: formData.allowed_tools,
          default_provider: formData.default_provider,
          default_model: formData.default_model,
          category: formData.category || undefined,
          description: formData.description || undefined,
          is_active: formData.is_active,
        };
        await agentPersonasApi.createPersona(createRequest);
      }
      onSubmit();
    } catch (err: any) {
      console.error('Error saving persona:', err);
      setError(err?.response?.data?.detail || 'Failed to save persona. Please try again.');
    } finally {
      setIsLoading(false);
    }
  };

  // Modal backdrop click handler
  const handleBackdropClick = (e: React.MouseEvent) => {
    if (e.target === e.currentTarget) {
      onCancel();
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
        maxWidth: '600px',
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
          <h2 style={{
            fontSize: '1.5rem',
            fontWeight: 'bold',
            color: 'white',
            margin: 0
          }}>
            {isEdit ? 'Edit Agent Persona' : 'Create Agent Persona'}
          </h2>
          <button
            onClick={onCancel}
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

        {/* Form */}
        <form onSubmit={handleSubmit} style={{ padding: '1.5rem' }}>
          {/* Error Message */}
          {error && (
            <div style={{
              padding: '1rem',
              backgroundColor: '#ef4444',
              color: 'white',
              borderRadius: '0.375rem',
              marginBottom: '1rem',
              fontSize: '0.875rem'
            }}>
              {error}
            </div>
          )}

          {/* Form Fields */}
          <PersonaFormFields
            formData={formData}
            onInputChange={handleInputChange}
          />

          {/* Tools Manager */}
          <ToolsManager
            allowedTools={formData.allowed_tools}
            onToolsChange={handleToolsChange}
          />

          {/* Form Actions */}
          <div style={{
            display: 'flex',
            justifyContent: 'flex-end',
            gap: '1rem',
            paddingTop: '1rem',
            borderTop: '1px solid #374151'
          }}>
            <button
              type="button"
              onClick={onCancel}
              disabled={isLoading}
              style={{
                padding: '0.75rem 1.5rem',
                backgroundColor: 'transparent',
                color: '#8FA8CC',
                border: '1px solid #374151',
                borderRadius: '0.375rem',
                fontSize: '0.875rem',
                cursor: 'pointer'
              }}
            >
              Cancel
            </button>
            <button
              type="submit"
              disabled={isLoading}
              style={{
                padding: '0.75rem 1.5rem',
                backgroundColor: '#00BFFF',
                color: 'white',
                border: 'none',
                borderRadius: '0.375rem',
                fontSize: '0.875rem',
                cursor: 'pointer',
                opacity: isLoading ? 0.7 : 1
              }}
            >
              {isLoading ? 'Saving...' : (isEdit ? 'Update Persona' : 'Create Persona')}
            </button>
          </div>
        </form>
      </div>
    </div>
  );
};