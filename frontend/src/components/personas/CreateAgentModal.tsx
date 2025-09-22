/**
 * CreateAgentModal - Modal component for creating new agent personas
 * Implements the "Create with Intent" workflow for user-guided agent generation
 */

import React, { useState, useEffect } from 'react';
import { Button } from '../ui/Button';
import { Input } from '../ui/Input';
import { Textarea } from '../ui/Textarea';
import { Select } from '../ui/Select';
import { Wand2 } from 'lucide-react';

interface CreateAgentModalProps {
  isOpen: boolean;
  onClose: () => void;
  onCreateAgent: (agentData: CreateAgentData) => void;
  editingAgent?: {
    id: string;
    name: string;
    category: string;
    description: string;
    backend_connection_id: string;
  } | null;
  onUpdateAgent?: (agentData: CreateAgentData & { id: string }) => void;
}

interface CreateAgentData {
  name: string;
  category: string;
  purpose: string;
  backend_connection_id: string;
}

const categories = [
  { value: 'research', label: 'Research & Analysis' },
  { value: 'content', label: 'Content & Documentation' },
  { value: 'orchestration', label: 'Team Orchestration' },
  { value: 'custom', label: 'Custom Agent' }
];

interface BackendConnection {
  id: string;
  name: string;
  description?: string;
  connection_type: 'vllm' | 'ollama' | 'lm_studio' | 'external_api';
  host?: string;
  port?: number;
  base_url?: string;
  is_active: boolean;
  health_status: 'healthy' | 'degraded' | 'down' | 'unknown';
  available_models: Array<{
    model_id: string;
    display_name: string;
    capabilities: string[];
  }>;
}

export const CreateAgentModal = ({ isOpen, onClose, onCreateAgent, editingAgent, onUpdateAgent }: CreateAgentModalProps) => {
  const isEditMode = !!editingAgent;
  const [formData, setFormData] = useState<CreateAgentData>({
    name: '',
    category: '',
    purpose: '',
    backend_connection_id: ''  // Will be set to first available connection
  });

  const [isGenerating, setIsGenerating] = useState(false);
  const [backendConnections, setBackendConnections] = useState<BackendConnection[]>([]);
  const [isLoadingConnections, setIsLoadingConnections] = useState(false);

  // Fetch backend connections when modal opens
  useEffect(() => {
    if (isOpen) {
      fetchBackendConnections();
    }
  }, [isOpen]);

  // Pre-fill form data when editing an agent
  useEffect(() => {
    if (isEditMode && editingAgent) {
      setFormData({
        name: editingAgent.name,
        category: editingAgent.category,
        purpose: editingAgent.description, // Map description to purpose
        backend_connection_id: editingAgent.backend_connection_id
      });
    } else if (!isEditMode) {
      // Reset form when in create mode
      setFormData({
        name: '',
        category: '',
        purpose: '',
        backend_connection_id: backendConnections.length > 0 ? backendConnections[0].id : ''
      });
    }
  }, [isEditMode, editingAgent, backendConnections]);

  const fetchBackendConnections = async () => {
    setIsLoadingConnections(true);
    try {
      // TODO: Replace with actual API call to /api/v1/backend-connections
      // For now, provide a default Ollama connection
      const defaultConnection: BackendConnection = {
        id: 'default-ollama',
        name: 'Local Ollama (Default)',
        description: 'Default local Ollama installation for agent processing',
        connection_type: 'ollama',
        host: 'localhost',
        port: 11434,
        is_active: true,
        health_status: 'healthy',
        available_models: [
          { model_id: 'llama2', display_name: 'Llama 2 7B', capabilities: ['chat', 'completion'] },
          { model_id: 'mistral', display_name: 'Mistral 7B', capabilities: ['chat', 'completion'] }
        ]
      };

      setBackendConnections([defaultConnection]);

      // Set the first available connection as default
      if (defaultConnection) {
        setFormData(prev => ({ ...prev, backend_connection_id: defaultConnection.id }));
      }
    } catch (error) {
      console.error('Failed to fetch backend connections:', error);
      // Provide fallback default connection
      const fallbackConnection: BackendConnection = {
        id: 'default-ollama',
        name: 'Local Ollama (Default)',
        description: 'Default local Ollama installation for agent processing',
        connection_type: 'ollama',
        host: 'localhost',
        port: 11434,
        is_active: true,
        health_status: 'unknown',
        available_models: []
      };
      setBackendConnections([fallbackConnection]);
      setFormData(prev => ({ ...prev, backend_connection_id: fallbackConnection.id }));
    } finally {
      setIsLoadingConnections(false);
    }
  };

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();

    if (!formData.name.trim() || !formData.category || !formData.purpose.trim() || !formData.backend_connection_id) {
      return;
    }

    setIsGenerating(true);

    try {
      if (isEditMode && editingAgent && onUpdateAgent) {
        // Update existing agent
        await onUpdateAgent({
          ...formData,
          id: editingAgent.id
        });
      } else {
        // Create new agent
        await onCreateAgent(formData);
      }

      // Reset form
      setFormData({
        name: '',
        category: '',
        purpose: '',
        backend_connection_id: backendConnections.length > 0 ? backendConnections[0].id : ''
      });

      onClose();
    } catch (error) {
      console.error(`Error ${isEditMode ? 'updating' : 'creating'} agent:`, error);
    } finally {
      setIsGenerating(false);
    }
  };

  const handleClose = () => {
    if (!isGenerating) {
      setFormData({
        name: '',
        category: '',
        purpose: '',
        backend_connection_id: backendConnections.length > 0 ? backendConnections[0].id : ''
      });
      onClose();
    }
  };

  if (!isOpen) return null;

  return (
    <div className="w-full h-full flex flex-col bg-navy-deep border-l border-gray-700 overflow-y-auto">
      {/* Header */}
      <div className="border-b border-gray-700" style={{ padding: '40px 40px 32px 40px' }}>
        <div style={{ marginLeft: '16px', marginTop: '16px' }}>
          <h2 className="text-3xl font-bold text-text-primary">
            {isEditMode ? 'Edit Agent Persona' : 'Create a New Agent Persona'}
          </h2>
          <p className="text-lg text-text-secondary mt-2">
            {isEditMode
              ? 'Update the configuration and settings for this agent'
              : 'Describe what you need and we\'ll generate a specialized agent for you'
            }
          </p>
        </div>
      </div>

      {/* Form */}
      <form onSubmit={handleSubmit} style={{ padding: '40px', display: 'flex', flexDirection: 'column', gap: '32px', flex: 1 }}>
        {/* Agent Name */}
        <div style={{ marginLeft: '16px', marginRight: '16px' }}>
          <label
            htmlFor="agent-name"
            className="block text-text-primary"
            style={{
              fontSize: '18px',
              fontWeight: '700',
              marginBottom: '12px',
              color: '#FFFFFF'
            }}
          >
            Agent Name
          </label>
          <Input
            id="agent-name"
            type="text"
            placeholder="e.g., Marketing Research Specialist"
            value={formData.name}
            onChange={(e) => setFormData(prev => ({ ...prev, name: e.target.value }))}
            disabled={isGenerating}
            required
            style={{
              fontSize: '16px',
              padding: '16px',
              height: '48px',
              border: '2px solid #4B5563',
              backgroundColor: '#1E3A5F',
              borderRadius: '8px',
              fontWeight: '500',
              width: '90%',
              maxWidth: '500px'
            }}
          />
        </div>

        {/* Category Selection */}
        <div style={{ marginLeft: '16px', marginRight: '16px' }}>
          <label
            htmlFor="agent-category"
            className="block text-text-primary"
            style={{
              fontSize: '18px',
              fontWeight: '700',
              marginBottom: '12px',
              color: '#FFFFFF'
            }}
          >
            Category <span style={{ color: '#F87171', fontSize: '16px' }}>*</span>
          </label>
          <Select
            id="agent-category"
            value={formData.category}
            onChange={(value) => setFormData(prev => ({ ...prev, category: value }))}
            disabled={isGenerating}
            placeholder="Choose the agent's primary function"
            required
            className="text-base p-3 h-13 border-2 border-gray-600 bg-navy-medium rounded-lg font-medium w-full max-w-lg"
          >
            {categories.map((category) => (
              <Select.Option key={category.value} value={category.value}>
                {category.label}
              </Select.Option>
            ))}
          </Select>
          <p style={{ fontSize: '14px', color: '#9CA3AF', marginTop: '8px', lineHeight: '1.5' }}>
            This helps determine what tools and capabilities the agent will have
          </p>
        </div>

        {/* Backend Connection Selection */}
        <div style={{ marginLeft: '16px', marginRight: '16px' }}>
          <label
            htmlFor="agent-backend"
            className="block text-text-primary"
            style={{
              fontSize: '18px',
              fontWeight: '700',
              marginBottom: '12px',
              color: '#FFFFFF'
            }}
          >
            Backend Connection <span style={{ color: '#F87171', fontSize: '16px' }}>*</span>
          </label>
          <Select
            id="agent-backend"
            value={formData.backend_connection_id}
            onChange={(value) => setFormData(prev => ({ ...prev, backend_connection_id: value }))}
            disabled={isGenerating}
            placeholder="Select the backend connection for this agent"
            required
            className="text-base p-3 h-13 border-2 border-gray-600 bg-navy-medium rounded-lg font-medium w-full max-w-lg"
          >
            {isLoadingConnections ? (
              <Select.Option value="">
                Loading connections...
              </Select.Option>
            ) : backendConnections.length > 0 ? (
              backendConnections.map((connection) => (
                <Select.Option key={connection.id} value={connection.id}>
                  <div style={{ display: 'flex', flexDirection: 'column' }}>
                    <span>{connection.name}</span>
                    <span style={{ fontSize: '12px', color: '#9CA3AF' }}>
                      {connection.connection_type} • {connection.host && connection.port ? `${connection.host}:${connection.port}` : connection.base_url} • {connection.available_models.length} models
                    </span>
                  </div>
                </Select.Option>
              ))
            ) : (
              <Select.Option value="">
                No backend connections available
              </Select.Option>
            )}
          </Select>
          <p style={{ fontSize: '14px', color: '#9CA3AF', marginTop: '8px', lineHeight: '1.5' }}>
            Choose which backend connection will process this agent's requests. <a href="/backend-connections" style={{ color: '#00BFFF', textDecoration: 'none' }}>Manage connections</a>
          </p>
        </div>

        {/* Purpose Description */}
        <div style={{ flex: 1, marginLeft: '16px', marginRight: '16px' }}>
          <label
            htmlFor="agent-purpose"
            className="block text-text-primary"
            style={{
              fontSize: '18px',
              fontWeight: '700',
              marginBottom: '12px',
              color: '#FFFFFF'
            }}
          >
            Purpose & Intent <span style={{ color: '#F87171', fontSize: '16px' }}>*</span>
          </label>
          <Textarea
            id="agent-purpose"
            placeholder="Describe what you want this agent to do. Be specific about the tasks, outputs, and outcomes you're looking for.

Example: I need an agent that can research competitors' pricing strategies, analyze market positioning, and generate executive summaries with actionable insights for product pricing decisions."
            value={formData.purpose}
            onChange={(e) => setFormData(prev => ({ ...prev, purpose: e.target.value }))}
            disabled={isGenerating}
            rows={12}
            required
            style={{
              fontSize: '16px',
              padding: '16px',
              border: '2px solid #4B5563',
              backgroundColor: '#1E3A5F',
              borderRadius: '8px',
              minHeight: '240px',
              lineHeight: '1.5',
              resize: 'none',
              fontWeight: '500',
              width: '95%',
              maxWidth: '650px'
            }}
          />
          <p style={{ fontSize: '14px', color: '#9CA3AF', marginTop: '8px', lineHeight: '1.5' }}>
            The more specific you are, the better your agent will be at helping you achieve your goals
          </p>
        </div>

        {/* Actions */}
        <div className="flex justify-end gap-6 pt-8 border-t border-gray-700/30 mt-auto">
          <Button
            type="button"
            variant="ghost"
            size="lg"
            onClick={handleClose}
            disabled={isGenerating}
            className="text-lg px-8 py-4 h-14 font-semibold"
          >
            Cancel
          </Button>
          <Button
            type="submit"
            size="lg"
            disabled={isGenerating || !formData.name.trim() || !formData.category || !formData.purpose.trim() || !formData.backend_connection_id}
            className="min-w-[200px] text-lg px-8 py-4 h-14 font-bold text-navy-deep bg-blue-electric hover:bg-blue-electric/90"
          >
            {isGenerating ? (
              <>
                <div className="animate-spin h-5 w-5 mr-3 border-2 border-current border-t-transparent rounded-full" />
                {isEditMode ? 'Updating...' : 'Generating...'}
              </>
            ) : (
              <>
                <Wand2 className="h-5 w-5 mr-3 group-hover:animate-pulse" />
                {isEditMode ? 'Update Agent' : 'Generate Agent'}
              </>
            )}
          </Button>
        </div>
      </form>
    </div>
  );
};