/**
 * EditConnectionModal - Modal for editing existing backend connections
 *
 * Pre-populated form for modifying connection settings including:
 * - Basic connection details (name, description, endpoint)
 * - AI model selection
 * - Connection-specific configuration options
 */

import React, { useState, useEffect } from 'react';
import { Button } from '../ui/Button';
import { Input } from '../ui/Input';
import { Textarea } from '../ui/Textarea';
import { Select } from '../ui/Select';
import { Server, Database, Globe, Cpu, X, Save } from 'lucide-react';

interface BackendConnection {
  connection_id: string;
  name: string;
  description?: string;
  connection_type: 'vllm' | 'ollama' | 'lm_studio' | 'external_api';
  host?: string;
  port?: number;
  base_url?: string;
  is_active: boolean;
  health_status: 'healthy' | 'degraded' | 'down' | 'unknown';
  last_health_check?: string;
  selected_model?: {
    model_id: string;
    display_name: string;
    context_length?: number;
    capabilities: string[];
  };
  available_models: Array<{
    model_id: string;
    display_name: string;
    context_length?: number;
    capabilities: string[];
  }>;
  avg_response_time_ms?: number;
  total_requests: number;
  successful_requests: number;
  failed_requests: number;
  created_at: string;
  updated_at: string;
  created_by?: string;
}

interface EditConnectionModalProps {
  isOpen: boolean;
  connection: BackendConnection | null;
  onClose: () => void;
  onUpdateConnection: (connectionId: string, connectionData: Partial<BackendConnection>) => void;
}

const getConnectionTypeIcon = (type: string) => {
  switch (type) {
    case 'vllm':
      return <Cpu className="h-5 w-5" />;
    case 'ollama':
      return <Server className="h-5 w-5" />;
    case 'lm_studio':
      return <Database className="h-5 w-5" />;
    case 'external_api':
      return <Globe className="h-5 w-5" />;
    default:
      return <Server className="h-5 w-5" />;
  }
};

const getConnectionTypeLabel = (type: string): string => {
  switch (type) {
    case 'vllm':
      return 'vLLM Server';
    case 'ollama':
      return 'Ollama';
    case 'lm_studio':
      return 'LM Studio';
    case 'external_api':
      return 'External API';
    default:
      return type;
  }
};

export const EditConnectionModal: React.FC<EditConnectionModalProps> = ({
  isOpen,
  connection,
  onClose,
  onUpdateConnection
}) => {
  const [formData, setFormData] = useState({
    name: '',
    description: '',
    host: '',
    port: '',
    base_url: '',
    selected_model_id: ''
  });

  const [isSubmitting, setIsSubmitting] = useState(false);

  // Populate form when connection changes
  useEffect(() => {
    if (connection) {
      setFormData({
        name: connection.name || '',
        description: connection.description || '',
        host: connection.host || '',
        port: connection.port?.toString() || '',
        base_url: connection.base_url || '',
        selected_model_id: connection.selected_model?.model_id || ''
      });
    }
  }, [connection]);

  const handleInputChange = (field: string, value: string) => {
    setFormData(prev => ({
      ...prev,
      [field]: value
    }));
  };

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!connection) return;

    setIsSubmitting(true);

    try {
      // Find the selected model from available models
      const selectedModel = connection.available_models.find(
        model => model.model_id === formData.selected_model_id
      );

      const updateData: Partial<BackendConnection> = {
        name: formData.name,
        description: formData.description,
        selected_model: selectedModel,
        updated_at: new Date().toISOString()
      };

      // Add connection-specific fields
      if (connection.connection_type === 'ollama' && formData.host && formData.port) {
        updateData.host = formData.host;
        updateData.port = parseInt(formData.port);
      } else if (connection.connection_type !== 'ollama' && formData.base_url) {
        updateData.base_url = formData.base_url;
      }

      await onUpdateConnection(connection.connection_id, updateData);
      onClose();
    } catch (error) {
      console.error('Failed to update connection:', error);
    } finally {
      setIsSubmitting(false);
    }
  };

  if (!isOpen || !connection) return null;

  return (
    <div
      style={{
        height: '100%',
        backgroundColor: '#0B1426',
        borderLeft: '1px solid #374151',
        display: 'flex',
        flexDirection: 'column'
      }}
    >
      {/* Header */}
      <div
        style={{
          backgroundColor: '#1A2B47',
          borderBottom: '1px solid #374151',
          padding: '24px'
        }}
      >
        <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between' }}>
          <div style={{ display: 'flex', alignItems: 'center', gap: '12px' }}>
            <div
              style={{
                padding: '8px',
                backgroundColor: 'rgba(147, 51, 234, 0.2)',
                borderRadius: '8px',
                border: '1px solid rgba(147, 51, 234, 0.3)'
              }}
            >
              {getConnectionTypeIcon(connection.connection_type)}
            </div>
            <div>
              <h2
                style={{
                  fontSize: '24px',
                  fontWeight: 'bold',
                  color: '#F9FAFB',
                  margin: '0 0 4px 0'
                }}
              >
                Edit Connection
              </h2>
              <p
                style={{
                  color: '#A855F7',
                  fontSize: '14px',
                  fontWeight: '500',
                  margin: '0'
                }}
              >
                {getConnectionTypeLabel(connection.connection_type)} Configuration
              </p>
            </div>
          </div>
          <Button
            onClick={onClose}
            variant="secondary"
            size="sm"
            style={{ padding: '0 12px', minWidth: '44px' }}
          >
            <X className="h-4 w-4" />
          </Button>
        </div>
      </div>

      {/* Form Content */}
      <div
        style={{
          flex: '1',
          overflowY: 'auto',
          padding: '32px',
          backgroundColor: '#0B1426'
        }}
      >
        <form onSubmit={handleSubmit}>
          {/* Basic Information Section */}
          <div
            style={{
              backgroundColor: 'rgba(52, 73, 94, 0.3)',
              borderRadius: '12px',
              padding: '28px',
              border: '2px solid rgba(59, 130, 246, 0.3)',
              marginBottom: '28px'
            }}
          >
            <h3
              style={{
                fontSize: '20px',
                fontWeight: '600',
                color: '#F9FAFB',
                marginBottom: '20px'
              }}
            >
              Basic Information
            </h3>
            <div style={{ display: 'flex', flexDirection: 'column', gap: '20px' }}>
              <div>
                <label
                  style={{
                    display: 'block',
                    fontSize: '12px',
                    color: '#9CA3AF',
                    fontWeight: '500',
                    textTransform: 'uppercase',
                    letterSpacing: '0.05em',
                    marginBottom: '8px'
                  }}
                >
                  Connection Name
                </label>
                <Input
                  value={formData.name}
                  onChange={(e) => handleInputChange('name', e.target.value)}
                  placeholder="Enter connection name"
                  required
                />
              </div>
              <div>
                <label
                  style={{
                    display: 'block',
                    fontSize: '12px',
                    color: '#9CA3AF',
                    fontWeight: '500',
                    textTransform: 'uppercase',
                    letterSpacing: '0.05em',
                    marginBottom: '8px'
                  }}
                >
                  Description
                </label>
                <Textarea
                  value={formData.description}
                  onChange={(e) => handleInputChange('description', e.target.value)}
                  placeholder="Optional description"
                  rows={3}
                />
              </div>
            </div>
          </div>

          {/* Connection Settings Section */}
          <div
            style={{
              backgroundColor: 'rgba(52, 73, 94, 0.3)',
              borderRadius: '12px',
              padding: '28px',
              border: '2px solid rgba(59, 130, 246, 0.3)',
              marginBottom: '28px'
            }}
          >
            <h3
              style={{
                fontSize: '20px',
                fontWeight: '600',
                color: '#F9FAFB',
                marginBottom: '20px'
              }}
            >
              Connection Settings
            </h3>
            <div style={{ display: 'flex', flexDirection: 'column', gap: '16px' }}>
              {connection.connection_type === 'ollama' ? (
                <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '16px' }}>
                  <div>
                    <label
                      style={{
                        display: 'block',
                        fontSize: '12px',
                        color: '#9CA3AF',
                        fontWeight: '500',
                        textTransform: 'uppercase',
                        letterSpacing: '0.05em',
                        marginBottom: '8px'
                      }}
                    >
                      Host
                    </label>
                    <Input
                      value={formData.host}
                      onChange={(e) => handleInputChange('host', e.target.value)}
                      placeholder="192.168.1.100"
                      required
                    />
                  </div>
                  <div>
                    <label
                      style={{
                        display: 'block',
                        fontSize: '12px',
                        color: '#9CA3AF',
                        fontWeight: '500',
                        textTransform: 'uppercase',
                        letterSpacing: '0.05em',
                        marginBottom: '8px'
                      }}
                    >
                      Port
                    </label>
                    <Input
                      type="number"
                      value={formData.port}
                      onChange={(e) => handleInputChange('port', e.target.value)}
                      placeholder="11434"
                      required
                    />
                  </div>
                </div>
              ) : (
                <div>
                  <label
                    style={{
                      display: 'block',
                      fontSize: '12px',
                      color: '#9CA3AF',
                      fontWeight: '500',
                      textTransform: 'uppercase',
                      letterSpacing: '0.05em',
                      marginBottom: '8px'
                    }}
                  >
                    Base URL
                  </label>
                  <Input
                    value={formData.base_url}
                    onChange={(e) => handleInputChange('base_url', e.target.value)}
                    placeholder="https://api.provider.com/v1"
                    required
                  />
                </div>
              )}
            </div>
          </div>

          {/* Model Selection Section */}
          <div
            style={{
              backgroundColor: 'rgba(52, 73, 94, 0.3)',
              borderRadius: '12px',
              padding: '28px',
              border: '2px solid rgba(59, 130, 246, 0.3)',
              marginBottom: '28px'
            }}
          >
            <h3
              style={{
                fontSize: '20px',
                fontWeight: '600',
                color: '#F9FAFB',
                marginBottom: '20px'
              }}
            >
              AI Model Selection
            </h3>
            <div>
              <label
                style={{
                  display: 'block',
                  fontSize: '12px',
                  color: '#9CA3AF',
                  fontWeight: '500',
                  textTransform: 'uppercase',
                  letterSpacing: '0.05em',
                  marginBottom: '8px'
                }}
              >
                Active Model
              </label>
              <Select
                value={formData.selected_model_id}
                onChange={(e) => handleInputChange('selected_model_id', e.target.value)}
                required
              >
                <option value="">Select a model...</option>
                {connection.available_models.map((model) => (
                  <option key={model.model_id} value={model.model_id}>
                    {model.display_name}
                    {model.context_length && ` (${model.context_length.toLocaleString()} ctx)`}
                  </option>
                ))}
              </Select>
            </div>
          </div>
        </form>
      </div>

      {/* Footer */}
      <div
        style={{
          borderTop: '1px solid #374151',
          padding: '24px',
          backgroundColor: '#1A2B47'
        }}
      >
        <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between' }}>
          <div
            style={{
              fontSize: '14px',
              color: '#9CA3AF'
            }}
          >
            Changes will be saved to this connection configuration
          </div>
          <div style={{ display: 'flex', gap: '16px' }}>
            <Button
              onClick={onClose}
              variant="secondary"
              disabled={isSubmitting}
            >
              Cancel
            </Button>
            <Button
              onClick={handleSubmit}
              variant="primary"
              disabled={isSubmitting}
            >
              <Save className="h-4 w-4 mr-2" />
              {isSubmitting ? 'Saving...' : 'Save Changes'}
            </Button>
          </div>
        </div>
      </div>
    </div>
  );
};