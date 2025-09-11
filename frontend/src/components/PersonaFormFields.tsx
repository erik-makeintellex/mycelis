/**
 * MYCELIS Platform - Persona Form Fields Component
 * Basic form fields for persona creation/editing
 */

import React from 'react';

interface PersonaFormFieldsProps {
  formData: {
    name: string;
    description: string;
    category: string;
    system_prompt: string;
    default_provider: string;
    default_model: string;
    is_active: boolean;
  };
  onInputChange: (field: string, value: any) => void;
}

export const PersonaFormFields: React.FC<PersonaFormFieldsProps> = ({
  formData,
  onInputChange,
}) => {
  const categories = [
    { value: '', label: 'No Category' },
    { value: 'financial', label: 'Financial' },
    { value: 'research', label: 'Research' },
    { value: 'writing', label: 'Writing' },
    { value: 'analysis', label: 'Analysis' },
    { value: 'creative', label: 'Creative' },
    { value: 'technical', label: 'Technical' },
  ];

  const providers = [
    { value: 'ollama', label: 'Ollama (Local)' },
    { value: 'openai', label: 'OpenAI' },
    { value: 'anthropic', label: 'Anthropic' },
    { value: 'local-ai', label: 'LocalAI' },
  ];

  const commonModels: Record<string, string[]> = {
    ollama: ['llama3.1:latest', 'llama3.1:8b', 'codellama:latest', 'mistral:latest'],
    openai: ['gpt-4', 'gpt-4-turbo', 'gpt-3.5-turbo'],
    anthropic: ['claude-3-opus', 'claude-3-sonnet', 'claude-3-haiku'],
    'local-ai': ['custom-model-1', 'custom-model-2'],
  };

  const fieldStyle = {
    width: '100%',
    padding: '0.75rem',
    borderRadius: '0.375rem',
    border: '1px solid #374151',
    backgroundColor: '#0B1426',
    color: 'white',
    fontSize: '0.875rem'
  };

  const labelStyle = {
    display: 'block',
    fontSize: '0.875rem',
    fontWeight: '500',
    color: 'white',
    marginBottom: '0.5rem'
  };

  return (
    <>
      {/* Name */}
      <div style={{ marginBottom: '1rem' }}>
        <label style={labelStyle}>Name *</label>
        <input
          type="text"
          value={formData.name}
          onChange={(e) => onInputChange('name', e.target.value)}
          required
          style={fieldStyle}
          placeholder="Enter persona name"
        />
      </div>

      {/* Description */}
      <div style={{ marginBottom: '1rem' }}>
        <label style={labelStyle}>Description</label>
        <input
          type="text"
          value={formData.description}
          onChange={(e) => onInputChange('description', e.target.value)}
          style={fieldStyle}
          placeholder="Brief description of this persona"
        />
      </div>

      {/* Category */}
      <div style={{ marginBottom: '1rem' }}>
        <label style={labelStyle}>Category</label>
        <select
          value={formData.category}
          onChange={(e) => onInputChange('category', e.target.value)}
          style={fieldStyle}
        >
          {categories.map(cat => (
            <option key={cat.value} value={cat.value}>
              {cat.label}
            </option>
          ))}
        </select>
      </div>

      {/* System Prompt */}
      <div style={{ marginBottom: '1rem' }}>
        <label style={labelStyle}>System Prompt *</label>
        <textarea
          value={formData.system_prompt}
          onChange={(e) => onInputChange('system_prompt', e.target.value)}
          required
          rows={6}
          style={{
            ...fieldStyle,
            resize: 'vertical'
          }}
          placeholder="Enter the system prompt that defines this agent's behavior and capabilities"
        />
      </div>

      {/* AI Model Configuration */}
      <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '1rem', marginBottom: '1rem' }}>
        <div>
          <label style={labelStyle}>Provider</label>
          <select
            value={formData.default_provider}
            onChange={(e) => onInputChange('default_provider', e.target.value)}
            style={fieldStyle}
          >
            {providers.map(provider => (
              <option key={provider.value} value={provider.value}>
                {provider.label}
              </option>
            ))}
          </select>
        </div>

        <div>
          <label style={labelStyle}>Model</label>
          <select
            value={formData.default_model}
            onChange={(e) => onInputChange('default_model', e.target.value)}
            style={fieldStyle}
          >
            {commonModels[formData.default_provider]?.map(model => (
              <option key={model} value={model}>
                {model}
              </option>
            ))}
          </select>
        </div>
      </div>

      {/* Active Status */}
      <div style={{ marginBottom: '1rem' }}>
        <label style={{
          display: 'flex',
          alignItems: 'center',
          gap: '0.5rem',
          fontSize: '0.875rem',
          color: 'white',
          cursor: 'pointer'
        }}>
          <input
            type="checkbox"
            checked={formData.is_active}
            onChange={(e) => onInputChange('is_active', e.target.checked)}
            style={{ width: '1rem', height: '1rem' }}
          />
          Active (available for team deployment)
        </label>
      </div>
    </>
  );
};