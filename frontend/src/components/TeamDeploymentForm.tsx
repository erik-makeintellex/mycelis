/**
 * Team Deployment Form Component
 * Form for deploying new Executive Briefing Teams
 */

import React, { useState } from 'react';
import { Loader2, Users } from 'lucide-react';

interface TeamDeploymentFormProps {
  onSubmit: (data: any) => Promise<void>;
  isLoading: boolean;
}

export const TeamDeploymentForm: React.FC<TeamDeploymentFormProps> = ({
  onSubmit,
  isLoading
}) => {
  const [formData, setFormData] = useState({
    name: '',
    description: '',
    ai_provider: 'ollama',
    model_name: 'llama3.1:latest',
    ollama_url: 'http://localhost:11434',
    configuration: {}
  });

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    if (isLoading) return;

    await onSubmit({
      ...formData,
      configuration: {
        ai_provider: formData.ai_provider,
        model: formData.model_name,
        ollama_url: formData.ollama_url,
        team_size: 3,
        specializations: ['research', 'analysis', 'writing']
      }
    });
  };

  const handleChange = (field: string, value: string) => {
    setFormData(prev => ({ ...prev, [field]: value }));
  };

  const formStyle = {
    display: 'flex',
    flexDirection: 'column' as const,
    gap: '1.5rem'
  };

  const gridStyle = {
    display: 'grid',
    gridTemplateColumns: '1fr 1fr',
    gap: '1.5rem',
    '@media (max-width: 768px)': {
      gridTemplateColumns: '1fr'
    }
  };

  const inputStyle = {
    width: '100%',
    padding: '0.75rem',
    backgroundColor: '#0D1A2E',
    border: '1px solid rgba(0, 191, 255, 0.3)',
    borderRadius: '0.5rem',
    color: 'white',
    fontSize: '1.125rem'
  };

  const labelStyle = {
    display: 'block',
    fontSize: '1.125rem',
    fontWeight: '500',
    color: 'white',
    marginBottom: '0.5rem'
  };

  return (
    <form onSubmit={handleSubmit} style={formStyle}>
      <div style={gridStyle}>
        {/* Team Name */}
        <div>
          <label htmlFor="name" style={labelStyle}>
            Team Name *
          </label>
          <input
            type="text"
            id="name"
            value={formData.name}
            onChange={(e) => handleChange('name', e.target.value)}
            style={inputStyle}
            placeholder="e.g., Executive Briefing Team Alpha"
            required
          />
        </div>

        {/* AI Provider */}
        <div>
          <label htmlFor="ai_provider" style={labelStyle}>
            AI Provider *
          </label>
          <select
            id="ai_provider"
            value={formData.ai_provider}
            onChange={(e) => handleChange('ai_provider', e.target.value)}
            style={inputStyle}
            required
          >
            <option value="ollama">Ollama (Local)</option>
            <option value="openai">OpenAI (Cloud)</option>
            <option value="anthropic">Anthropic (Cloud)</option>
          </select>
        </div>

        {/* Ollama Server URL - only show when Ollama is selected */}
        {formData.ai_provider === 'ollama' && (
          <div>
            <label htmlFor="ollama_url" style={labelStyle}>
              Ollama Server URL *
            </label>
            <input
              type="url"
              id="ollama_url"
              value={formData.ollama_url}
              onChange={(e) => handleChange('ollama_url', e.target.value)}
              style={inputStyle}
              placeholder="http://localhost:11434"
              required
            />
            <div style={{
              fontSize: '0.875rem',
              color: '#8FA8CC',
              marginTop: '0.25rem'
            }}>
              Enter the URL where your Ollama server is running
            </div>
          </div>
        )}
      </div>

      {/* Description */}
      <div>
        <label htmlFor="description" style={labelStyle}>
          Description
        </label>
        <textarea
          id="description"
          value={formData.description}
          onChange={(e) => handleChange('description', e.target.value)}
          rows={3}
          style={{
            ...inputStyle,
            resize: 'vertical' as const,
            minHeight: '4rem'
          }}
          placeholder="Describe the purpose and objectives of this team..."
        />
      </div>

      {/* Model Selection */}
      <div>
        <label htmlFor="model_name" style={labelStyle}>
          AI Model
        </label>
        <select
          id="model_name"
          value={formData.model_name}
          onChange={(e) => handleChange('model_name', e.target.value)}
          style={inputStyle}
        >
          {formData.ai_provider === 'ollama' && (
            <>
              <option value="llama3.1:latest">Llama 3.1 (Latest)</option>
              <option value="qwen2.5:7b">Qwen 2.5 (7B)</option>
              <option value="deepseek-coder:latest">DeepSeek Coder</option>
            </>
          )}
          {formData.ai_provider === 'openai' && (
            <>
              <option value="gpt-4">GPT-4</option>
              <option value="gpt-4-turbo">GPT-4 Turbo</option>
              <option value="gpt-3.5-turbo">GPT-3.5 Turbo</option>
            </>
          )}
          {formData.ai_provider === 'anthropic' && (
            <>
              <option value="claude-3-sonnet">Claude 3 Sonnet</option>
              <option value="claude-3-haiku">Claude 3 Haiku</option>
            </>
          )}
        </select>
      </div>

      {/* Team Configuration Preview */}
      <div style={{
        backgroundColor: 'rgba(13, 26, 46, 0.5)',
        borderRadius: '0.5rem',
        padding: '1rem'
      }}>
        <h4 style={{
          fontSize: '1.125rem',
          fontWeight: '500',
          color: 'white',
          marginBottom: '0.5rem'
        }}>Team Configuration</h4>
        <div style={{ fontSize: '1rem', color: '#8FA8CC' }}>
          <div style={{ display: 'flex', justifyContent: 'space-between', marginBottom: '0.25rem' }}>
            <span>Team Size:</span>
            <span>3 Agents</span>
          </div>
          <div style={{ display: 'flex', justifyContent: 'space-between', marginBottom: '0.25rem' }}>
            <span>Specializations:</span>
            <span>Research, Analysis, Writing</span>
          </div>
          <div style={{ display: 'flex', justifyContent: 'space-between', marginBottom: '0.25rem' }}>
            <span>Provider:</span>
            <span style={{ textTransform: 'capitalize' }}>{formData.ai_provider}</span>
          </div>
          {formData.ai_provider === 'ollama' && (
            <div style={{ display: 'flex', justifyContent: 'space-between', marginBottom: '0.25rem' }}>
              <span>Ollama URL:</span>
              <span style={{ fontSize: '0.875rem' }}>{formData.ollama_url}</span>
            </div>
          )}
          <div style={{ display: 'flex', justifyContent: 'space-between' }}>
            <span>Model:</span>
            <span>{formData.model_name}</span>
          </div>
        </div>
      </div>

      {/* Submit Button */}
      <button
        type="submit"
        disabled={isLoading || !formData.name}
        style={{
          width: '100%',
          padding: '0.75rem 1.5rem',
          backgroundColor: isLoading || !formData.name ? '#666' : '#00BFFF',
          color: isLoading || !formData.name ? '#ccc' : '#0D1A2E',
          border: 'none',
          borderRadius: '0.5rem',
          fontSize: '1.125rem',
          fontWeight: '500',
          cursor: isLoading || !formData.name ? 'not-allowed' : 'pointer',
          display: 'flex',
          alignItems: 'center',
          justifyContent: 'center',
          gap: '0.5rem'
        }}
      >
        {isLoading ? (
          <>
            <Loader2 size={16} style={{ animation: 'spin 1s linear infinite' }} />
            Deploying Team...
          </>
        ) : (
          <>
            <Users size={16} />
            Deploy Executive Briefing Team
          </>
        )}
      </button>

      {/* Deployment Note */}
      <div style={{
        backgroundColor: 'rgba(0, 191, 255, 0.1)',
        border: '1px solid rgba(0, 191, 255, 0.2)',
        borderRadius: '0.5rem',
        padding: '1rem'
      }}>
        <p style={{
          fontSize: '1.125rem',
          color: '#00BFFF',
          margin: 0
        }}>
          <strong>Note:</strong> Team deployment typically takes 30-60 seconds. 
          The team will appear in the Teams tab once deployment is complete and agents are initialized.
        </p>
      </div>
    </form>
  );
};