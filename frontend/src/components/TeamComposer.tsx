/**
 * MYCELIS Platform - Team Composer Component
 * Updated deployment form using saved Agent Personas
 */

import React, { useState, useEffect } from 'react';
import { Loader2, Users } from 'lucide-react';
import { agentPersonasApi, AgentPersona } from '../services/agentPersonas';
import { externalProvidersApi, ExternalProvider } from '../services/api/externalProvidersApi';
import { SelectedPersonasSummary } from './SelectedPersonasSummary';
import { CompactAgentCard, AgentCardProvider } from './ui/CompactAgentCard';

interface TeamComposerProps {
  onSubmit: (data: any) => Promise<void>;
  isLoading: boolean;
}

const TeamComposerContent: React.FC<TeamComposerProps> = ({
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

  // External providers state
  const [externalProviders, setExternalProviders] = useState<ExternalProvider[]>([]);
  const [isLoadingProviders, setIsLoadingProviders] = useState(true);

  // Load available personas and providers on component mount
  useEffect(() => {
    loadAvailablePersonas();
    loadExternalProviders();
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

  const loadExternalProviders = async () => {
    try {
      setIsLoadingProviders(true);
      const providers = await externalProvidersApi.list();
      setExternalProviders(providers.filter(p => p.status === 'active'));
    } catch (error) {
      console.error('Error loading external providers:', error);
      // Fail silently - external providers are optional
    } finally {
      setIsLoadingProviders(false);
    }
  };

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    if (isLoading || formData.selectedPersonas.length === 0) return;

    const selectedPersonaObjects = availablePersonas.filter(p => 
      formData.selectedPersonas.includes(p.persona_id)
    );

    // Determine if selected provider is external
    const selectedExternalProvider = externalProviders.find(p => p.id === formData.ai_provider);

    await onSubmit({
      name: formData.name,
      description: formData.description,
      personas: selectedPersonaObjects,
      configuration: {
        ai_provider: formData.ai_provider,
        ollama_url: formData.ollama_url,
        team_size: formData.selectedPersonas.length,
        external_provider: selectedExternalProvider || null,
        is_external: !!selectedExternalProvider,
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
            {isLoadingProviders && (
              <option disabled>Loading external providers...</option>
            )}
            {externalProviders.map((provider) => (
              <option key={provider.id} value={provider.id}>
                {provider.name} ({provider.provider_type})
              </option>
            ))}
            {!isLoadingProviders && externalProviders.length === 0 && (
              <option disabled>No external providers configured</option>
            )}
          </select>
          {!isLoadingProviders && externalProviders.length === 0 && (
            <div style={{ fontSize: '0.875rem', color: '#8FA8CC', marginTop: '0.25rem' }}>
              <a href="/settings/connected-services" style={{ color: '#00BFFF', textDecoration: 'underline' }}>
                Add external providers
              </a> to use external AI models
            </div>
          )}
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
        
        {isLoadingPersonas ? (
          <div style={{ textAlign: 'center', padding: '2rem' }}>
            <Loader2 className="w-6 h-6 animate-spin" />
            <p>Loading personas...</p>
          </div>
        ) : personasError ? (
          <div style={{ textAlign: 'center', padding: '2rem' }}>
            <p style={{ color: '#ef4444' }}>{personasError}</p>
            <button onClick={loadAvailablePersonas} style={{ marginTop: '1rem', padding: '0.5rem 1rem', borderRadius: '0.25rem', backgroundColor: '#3b82f6', color: 'white', border: 'none' }}>
              Retry
            </button>
          </div>
        ) : (
          <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fill, minmax(320px, 1fr))', gap: '0.5rem', marginTop: '1rem' }}>
            {availablePersonas.map((persona) => (
              <div key={persona.persona_id} onClick={() => handlePersonaToggle(persona.persona_id)} style={{ cursor: 'pointer' }}>
                <CompactAgentCard
                  persona={{
                    id: persona.persona_id,
                    name: persona.name,
                    category: persona.category || 'Custom',
                    description: persona.description || 'No description',
                    capabilities: persona.system_prompt ? [persona.system_prompt.substring(0, 100) + '...'] : ['AI Agent with specialized capabilities'],
                    tools: persona.allowed_tools,
                    status: persona.is_active ? 'Active' : 'Inactive',
                    lastUpdated: persona.updated_at || new Date().toISOString(),
                    provider: 'Local System',
                    backend_connection_id: persona.backend_connection_id || 'default-ollama'
                  }}
                  variant={formData.selectedPersonas.includes(persona.persona_id) ? 'selected' : 'library'}
                  onAddToTeam={() => handlePersonaToggle(persona.persona_id)}
                  onRemoveFromTeam={() => handlePersonaToggle(persona.persona_id)}
                />
              </div>
            ))}
          </div>
        )}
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

export const TeamComposer: React.FC<TeamComposerProps> = (props) => {
  return (
    <AgentCardProvider>
      <TeamComposerContent {...props} />
    </AgentCardProvider>
  );
};
