/**
 * MYCELIS Platform - Team Composer Component
 * Updated deployment form using saved Agent Personas
 */

import React, { useState, useEffect } from 'react';
import { Loader2, Users } from 'lucide-react';
import { agentPersonasApi, AgentPersona } from '../services/agentPersonas';
import { PersonaSelectionGrid } from './PersonaSelectionGrid';
import { SelectedPersonasSummary } from './SelectedPersonasSummary';

interface TeamComposerProps {
  onSubmit: (data: any) => Promise<void>;
  isLoading: boolean;
}

export const TeamComposer: React.FC<TeamComposerProps> = ({
  onSubmit,
  isLoading
}) => {
  const [formData, setFormData] = useState({
    name: '',
    description: '',
    ai_provider: 'ollama',
    ollama_url: 'http://localhost:11434',
    selectedPersonas: [] as string[], // Array of persona IDs
  });

  const [availablePersonas, setAvailablePersonas] = useState<AgentPersona[]>([]);
  const [isLoadingPersonas, setIsLoadingPersonas] = useState(true);
  const [personasError, setPersonasError] = useState<string | null>(null);

  // Load available personas on component mount
  useEffect(() => {
    loadAvailablePersonas();
  }, []);

  const loadAvailablePersonas = async () => {
    try {
      setIsLoadingPersonas(true);
      setPersonasError(null);
      const response = await agentPersonasApi.listPersonas({
        is_active: true,
        limit: 100,
      });
      setAvailablePersonas(response.personas);
    } catch (error) {
      console.error('Error loading personas:', error);
      setPersonasError('Failed to load agent personas. Please try again.');
    } finally {
      setIsLoadingPersonas(false);
    }
  };

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    if (isLoading || formData.selectedPersonas.length === 0) return;

    const selectedPersonaObjects = availablePersonas.filter(p => 
      formData.selectedPersonas.includes(p.persona_id)
    );

    await onSubmit({
      name: formData.name,
      description: formData.description,
      personas: selectedPersonaObjects,
      configuration: {
        ai_provider: formData.ai_provider,
        ollama_url: formData.ollama_url,
        team_size: formData.selectedPersonas.length,
      }
    });
  };

  const handleChange = (field: string, value: string) => {
    setFormData(prev => ({ ...prev, [field]: value }));
  };

  const handlePersonaToggle = (personaId: string) => {
    setFormData(prev => ({
      ...prev,
      selectedPersonas: prev.selectedPersonas.includes(personaId)
        ? prev.selectedPersonas.filter(id => id !== personaId)
        : [...prev.selectedPersonas, personaId]
    }));
  };

  const getSelectedPersonas = () => {
    return availablePersonas.filter(p => formData.selectedPersonas.includes(p.persona_id));
  };


  const inputStyle = {
    width: '100%',
    padding: '0.75rem',
    backgroundColor: '#0D1A2E',
    border: '1px solid rgba(0, 191, 255, 0.3)',
    borderRadius: '0.5rem',
    color: 'white',
    fontSize: '1rem'
  };

  const labelStyle = {
    display: 'block',
    fontSize: '1rem',
    fontWeight: '500',
    color: 'white',
    marginBottom: '0.5rem'
  };

  return (
    <form onSubmit={handleSubmit} style={{ display: 'flex', flexDirection: 'column', gap: '1.5rem' }}>
      {/* Basic Team Information */}
      <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '1.5rem' }}>
        <div>
          <label style={labelStyle}>Team Name *</label>
          <input
            type="text"
            value={formData.name}
            onChange={(e) => handleChange('name', e.target.value)}
            style={inputStyle}
            placeholder="e.g., Executive Briefing Team Alpha"
            required
          />
        </div>

        <div>
          <label style={labelStyle}>AI Provider *</label>
          <select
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
      </div>

      {/* Ollama URL - only show when Ollama is selected */}
      {formData.ai_provider === 'ollama' && (
        <div>
          <label style={labelStyle}>Ollama Server URL *</label>
          <input
            type="url"
            value={formData.ollama_url}
            onChange={(e) => handleChange('ollama_url', e.target.value)}
            style={inputStyle}
            placeholder="http://localhost:11434"
            required
          />
          <div style={{ fontSize: '0.875rem', color: '#8FA8CC', marginTop: '0.25rem' }}>
            Enter the URL where your Ollama server is running
          </div>
        </div>
      )}

      {/* Description */}
      <div>
        <label style={labelStyle}>Description</label>
        <textarea
          value={formData.description}
          onChange={(e) => handleChange('description', e.target.value)}
          rows={3}
          style={{ ...inputStyle, resize: 'vertical', minHeight: '4rem' }}
          placeholder="Describe the purpose and objectives of this team..."
        />
      </div>

      {/* Agent Persona Selection */}
      <div>
        <label style={labelStyle}>
          Select Agent Personas ({formData.selectedPersonas.length} selected)
        </label>
        
        <PersonaSelectionGrid
          personas={availablePersonas}
          selectedPersonas={formData.selectedPersonas}
          isLoading={isLoadingPersonas}
          error={personasError}
          onPersonaToggle={handlePersonaToggle}
          onRetry={loadAvailablePersonas}
        />
      </div>

      {/* Selected Personas Summary */}
      <SelectedPersonasSummary
        selectedPersonas={getSelectedPersonas()}
        onRemovePersona={handlePersonaToggle}
      />

      {/* Submit Button */}
      <button
        type="submit"
        disabled={isLoading || !formData.name || formData.selectedPersonas.length === 0}
        style={{
          width: '100%',
          padding: '0.75rem 1.5rem',
          backgroundColor: isLoading || !formData.name || formData.selectedPersonas.length === 0 
            ? '#666' 
            : '#00BFFF',
          color: isLoading || !formData.name || formData.selectedPersonas.length === 0 
            ? '#ccc' 
            : '#0D1A2E',
          border: 'none',
          borderRadius: '0.5rem',
          fontSize: '1rem',
          fontWeight: '500',
          cursor: isLoading || !formData.name || formData.selectedPersonas.length === 0 
            ? 'not-allowed' 
            : 'pointer',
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
            Deploy AI Team ({formData.selectedPersonas.length} agents)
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
          fontSize: '1rem',
          color: '#00BFFF',
          margin: 0
        }}>
          <strong>Note:</strong> Team deployment typically takes 30-60 seconds. 
          Each selected persona will be instantiated as an agent in your team.
        </p>
      </div>
    </form>
  );
};