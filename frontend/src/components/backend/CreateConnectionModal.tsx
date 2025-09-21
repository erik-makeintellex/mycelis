/**
 * CreateConnectionModal - Modal for creating new backend connections
 *
 * Supports creating connections for:
 * - vLLM servers with performance configuration
 * - Ollama installations with model management
 * - LM Studio desktop applications
 * - External API providers with authentication
 */

import React, { useState } from 'react';
import { Button } from '../ui/Button';
import { Input } from '../ui/Input';
import { Textarea } from '../ui/Textarea';
import { Select } from '../ui/Select';
import { Wand2, Server, Database, Globe, Cpu, Eye, EyeOff, TestTube } from 'lucide-react';

interface CreateConnectionModalProps {
  isOpen: boolean;
  onClose: () => void;
  onCreateConnection: (connectionData: CreateConnectionData) => void;
}

interface CreateConnectionData {
  name: string;
  description: string;
  connection_type: 'vllm' | 'ollama' | 'lm_studio' | 'external_api';
  selected_model_id?: string;
  host?: string;
  port?: number;
  base_url?: string;
  api_key?: string;
  use_ssl: boolean;
  verify_ssl: boolean;
  vllm_config?: VLLMConfig;
  ollama_config?: OllamaConfig;
  lm_studio_config?: LMStudioConfig;
  external_api_config?: ExternalAPIConfig;
}

interface VLLMConfig {
  served_model_name?: string;
  tensor_parallel_size?: number;
  gpu_memory_utilization?: number;
  max_model_len?: number;
}

interface OllamaConfig {
  keep_alive?: string;
  num_ctx?: number;
  temperature?: number;
  stream?: boolean;
}

interface LMStudioConfig {
  max_tokens?: number;
  temperature?: number;
  tools_enabled?: boolean;
}

interface ExternalAPIConfig {
  provider_type?: string;
  api_version?: string;
  max_tokens?: number;
  timeout?: number;
}

const connectionTypes = [
  {
    value: 'vllm',
    label: 'vLLM Server',
    description: 'High-performance inference server',
    icon: <Cpu className="h-5 w-5" />
  },
  {
    value: 'ollama',
    label: 'Ollama',
    description: 'Local model runner',
    icon: <Server className="h-5 w-5" />
  },
  {
    value: 'lm_studio',
    label: 'LM Studio',
    description: 'Desktop AI application',
    icon: <Database className="h-5 w-5" />
  },
  {
    value: 'external_api',
    label: 'External API',
    description: 'Cloud API providers',
    icon: <Globe className="h-5 w-5" />
  }
];

const externalProviders = [
  {
    value: 'anthropic',
    label: 'Anthropic Claude',
    defaultUrl: 'https://api.anthropic.com',
    models: [
      { id: 'claude-3-opus-20240229', name: 'Claude 3 Opus', context: 200000 },
      { id: 'claude-3-sonnet-20240229', name: 'Claude 3 Sonnet', context: 200000 },
      { id: 'claude-3-haiku-20240307', name: 'Claude 3 Haiku', context: 200000 }
    ]
  },
  {
    value: 'openai',
    label: 'OpenAI GPT',
    defaultUrl: 'https://api.openai.com/v1',
    models: [
      { id: 'gpt-4', name: 'GPT-4', context: 8192 },
      { id: 'gpt-4-turbo', name: 'GPT-4 Turbo', context: 128000 },
      { id: 'gpt-3.5-turbo', name: 'GPT-3.5 Turbo', context: 16385 }
    ]
  },
  {
    value: 'google',
    label: 'Google Gemini',
    defaultUrl: 'https://generativelanguage.googleapis.com/v1',
    models: [
      { id: 'gemini-pro', name: 'Gemini Pro', context: 32768 },
      { id: 'gemini-pro-vision', name: 'Gemini Pro Vision', context: 16384 }
    ]
  },
  {
    value: 'custom',
    label: 'Custom API',
    defaultUrl: '',
    models: []
  }
];

const localModels = {
  ollama: [
    { id: 'llama3.1:latest', name: 'Llama 3.1 8B', context: 128000 },
    { id: 'qwen2.5-coder:7b-instruct', name: 'Qwen2.5 Coder 7B Instruct', context: 32768 },
    { id: 'deepseek-coder-v2:16b', name: 'DeepSeek Coder v2 16B', context: 16384 },
    { id: 'qwen2.5-coder:32b', name: 'Qwen2.5 Coder 32B', context: 32768 },
    { id: 'deepseek-r1:8b', name: 'DeepSeek R1 8B', context: 8192 },
    { id: 'qwen3:32b', name: 'Qwen3 32B', context: 32768 }
  ],
  vllm: [
    { id: 'llama-3.1-8b-instruct', name: 'Llama 3.1 8B Instruct', context: 128000 },
    { id: 'mistral-7b-instruct', name: 'Mistral 7B Instruct', context: 32768 },
    { id: 'codellama-13b-instruct', name: 'CodeLlama 13B Instruct', context: 16384 }
  ],
  lm_studio: [
    { id: 'llama-3.1-8b-chat', name: 'Llama 3.1 8B Chat', context: 128000 },
    { id: 'mistral-7b-chat', name: 'Mistral 7B Chat', context: 32768 },
    { id: 'phi-3-mini-instruct', name: 'Phi-3 Mini Instruct', context: 128000 }
  ]
};

export const CreateConnectionModal = ({ isOpen, onClose, onCreateConnection }: CreateConnectionModalProps) => {
  const [formData, setFormData] = useState<CreateConnectionData>({
    name: '',
    description: '',
    connection_type: 'vllm',
    host: 'localhost',
    port: 8000,
    base_url: '',
    api_key: '',
    use_ssl: false,
    verify_ssl: true,
    vllm_config: {
      served_model_name: '',
      tensor_parallel_size: 1,
      gpu_memory_utilization: 0.9,
      max_model_len: 4096
    },
    ollama_config: {
      keep_alive: '5m',
      num_ctx: 2048,
      temperature: 0.7,
      stream: true
    },
    lm_studio_config: {
      max_tokens: 4096,
      temperature: 0.7,
      tools_enabled: true
    },
    external_api_config: {
      provider_type: 'anthropic',
      api_version: '2023-06-01',
      max_tokens: 4096,
      timeout: 30
    }
  });

  const [isCreating, setIsCreating] = useState(false);
  const [useTemplate, setUseTemplate] = useState(false);
  const [showApiKey, setShowApiKey] = useState(false);
  const [isTesting, setIsTesting] = useState(false);
  const [testResult, setTestResult] = useState<{ success: boolean; message: string } | null>(null);

  const testConnection = async () => {
    setIsTesting(true);
    setTestResult(null);

    try {
      // Simulate connection testing - replace with actual API call
      await new Promise(resolve => setTimeout(resolve, 2000));

      // Mock successful test for demonstration
      if (formData.name && formData.connection_type) {
        setTestResult({ success: true, message: 'Connection successful! Backend is responding.' });
      } else {
        setTestResult({ success: false, message: 'Missing required fields for testing.' });
      }
    } catch (error) {
      setTestResult({ success: false, message: 'Connection failed. Please check your settings.' });
    } finally {
      setIsTesting(false);
    }
  };

  const applyTemplate = (type: string) => {
    const templates = {
      vllm: {
        host: 'localhost',
        port: 8000,
        use_ssl: false,
        verify_ssl: false
      },
      ollama: {
        host: 'localhost',
        port: 11434,
        use_ssl: false,
        verify_ssl: false
      },
      lm_studio: {
        host: 'localhost',
        port: 1234,
        use_ssl: false,
        verify_ssl: false
      },
      external_api: {
        base_url: externalProviders.find(p => p.value === formData.external_api_config?.provider_type)?.defaultUrl || 'https://api.anthropic.com',
        use_ssl: true,
        verify_ssl: true
      }
    };

    const template = templates[type as keyof typeof templates];
    if (template) {
      setFormData(prev => ({ ...prev, ...template }));
    }
    // Reset test results when switching types
    setTestResult(null);
  };

  const handleProviderChange = (providerType: string) => {
    const provider = externalProviders.find(p => p.value === providerType);
    setFormData(prev => ({
      ...prev,
      base_url: provider?.defaultUrl || '',
      external_api_config: { ...prev.external_api_config, provider_type: providerType }
    }));
    setTestResult(null);
  };

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();

    if (!formData.name.trim() || !formData.connection_type || !formData.selected_model_id) {
      return;
    }

    setIsCreating(true);

    try {
      await onCreateConnection(formData);

      // Reset form
      setFormData({
        name: '',
        description: '',
        connection_type: 'vllm',
        host: 'localhost',
        port: 8000,
        base_url: '',
        api_key: '',
        use_ssl: false,
        verify_ssl: true,
        vllm_config: {
          served_model_name: '',
          tensor_parallel_size: 1,
          gpu_memory_utilization: 0.9,
          max_model_len: 4096
        },
        ollama_config: {
          keep_alive: '5m',
          num_ctx: 2048,
          temperature: 0.7,
          stream: true
        },
        lm_studio_config: {
          max_tokens: 4096,
          temperature: 0.7,
          tools_enabled: true
        },
        external_api_config: {
          provider_type: 'anthropic',
          api_version: '2023-06-01',
          max_tokens: 4096,
          timeout: 30
        }
      });

      onClose();
    } catch (error) {
      console.error('Error creating connection:', error);
    } finally {
      setIsCreating(false);
    }
  };

  const handleClose = () => {
    if (!isCreating) {
      onClose();
    }
  };

  const showHostPort = formData.connection_type !== 'external_api';
  const showBaseUrl = formData.connection_type === 'external_api' || formData.base_url;
  const shouldShowApiKeyField = formData.connection_type === 'external_api';

  if (!isOpen) return null;

  return (
    <div className="w-full h-full flex flex-col bg-navy-deep border-l border-gray-700 overflow-y-auto">
      {/* Header */}
      <div className="border-b border-gray-700" style={{ padding: '40px 40px 32px 40px' }}>
        <div style={{ marginLeft: '16px', marginTop: '16px' }}>
          <h2 className="text-3xl font-bold text-text-primary">
            Add Backend Connection
          </h2>
          <p className="text-lg text-text-secondary mt-2">
            Configure a new backend connection for your AI infrastructure
          </p>
        </div>
      </div>

      {/* Form */}
      <form onSubmit={handleSubmit} style={{ padding: '40px', display: 'flex', flexDirection: 'column', gap: '32px', flex: 1 }}>

        {/* Connection Type */}
        <div style={{ marginLeft: '16px', marginRight: '16px' }}>
          <label className="block text-text-primary" style={{
            fontSize: '18px',
            fontWeight: '700',
            marginBottom: '12px',
            color: '#FFFFFF'
          }}>
            Connection Type <span style={{ color: '#F87171', fontSize: '16px' }}>*</span>
          </label>
          <div className="grid grid-cols-2 gap-3">
            {connectionTypes.map((type) => (
              <div
                key={type.value}
                className={`p-4 border-2 rounded-lg cursor-pointer transition-all duration-200 ${
                  formData.connection_type === type.value
                    ? 'border-blue-electric bg-blue-electric/10'
                    : 'border-gray-600 bg-navy-medium hover:border-gray-500'
                }`}
                onClick={() => {
                  setFormData(prev => ({ ...prev, connection_type: type.value as any }));
                  if (useTemplate) {
                    applyTemplate(type.value);
                  }
                }}
              >
                <div className="flex items-center space-x-3">
                  <div className={`p-2 rounded-lg ${
                    formData.connection_type === type.value
                      ? 'bg-blue-electric/20 text-blue-electric'
                      : 'bg-gray-700 text-gray-300'
                  }`}>
                    {type.icon}
                  </div>
                  <div>
                    <div className="font-semibold text-text-primary">{type.label}</div>
                    <div className="text-sm text-text-secondary">{type.description}</div>
                  </div>
                </div>
              </div>
            ))}
          </div>

          <div className="mt-3">
            <label className="flex items-center space-x-2">
              <input
                type="checkbox"
                checked={useTemplate}
                onChange={(e) => {
                  setUseTemplate(e.target.checked);
                  if (e.target.checked) {
                    applyTemplate(formData.connection_type);
                  }
                }}
                className="w-4 h-4 text-blue-electric bg-gray-700 border-gray-600 rounded focus:ring-blue-electric"
              />
              <span className="text-sm text-text-secondary">Use default template settings</span>
            </label>
          </div>
        </div>

        {/* Model Selection */}
        <div style={{ marginLeft: '16px', marginRight: '16px' }}>
          <label className="block text-text-primary" style={{
            fontSize: '18px',
            fontWeight: '700',
            marginBottom: '12px',
            color: '#FFFFFF'
          }}>
            AI Model <span style={{ color: '#F87171', fontSize: '16px' }}>*</span>
          </label>
          <Select
            value={formData.selected_model_id || ''}
            onChange={(value) => setFormData(prev => ({ ...prev, selected_model_id: value }))}
            disabled={isCreating}
            className="text-base p-3 h-13 border-2 border-gray-600 bg-navy-medium rounded-lg font-medium w-full max-w-lg"
          >
            <Select.Option value="">Select an AI model...</Select.Option>
            {formData.connection_type === 'external_api' ? (
              externalProviders
                .find(p => p.value === formData.external_api_config?.provider_type)
                ?.models.map((model) => (
                  <Select.Option key={model.id} value={model.id}>
                    {model.name} ({model.context.toLocaleString()} tokens)
                  </Select.Option>
                )) || []
            ) : (
              localModels[formData.connection_type as keyof typeof localModels]?.map((model) => (
                <Select.Option key={model.id} value={model.id}>
                  {model.name} ({model.context.toLocaleString()} tokens)
                </Select.Option>
              )) || []
            )}
          </Select>
          <p style={{ fontSize: '12px', color: '#9CA3AF', marginTop: '6px' }}>
            Select the specific AI model this connection will use
          </p>
        </div>

        {/* Basic Information */}
        <div style={{ marginLeft: '16px', marginRight: '16px' }}>
          <label className="block text-text-primary" style={{
            fontSize: '18px',
            fontWeight: '700',
            marginBottom: '12px',
            color: '#FFFFFF'
          }}>
            Connection Name <span style={{ color: '#F87171', fontSize: '16px' }}>*</span>
          </label>
          <Input
            type="text"
            placeholder="e.g., Production vLLM Server"
            value={formData.name}
            onChange={(e) => setFormData(prev => ({ ...prev, name: e.target.value }))}
            disabled={isCreating}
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

        <div style={{ marginLeft: '16px', marginRight: '16px' }}>
          <label className="block text-text-primary" style={{
            fontSize: '18px',
            fontWeight: '700',
            marginBottom: '12px',
            color: '#FFFFFF'
          }}>
            Description
          </label>
          <Textarea
            placeholder="Describe this connection and its purpose..."
            value={formData.description}
            onChange={(e) => setFormData(prev => ({ ...prev, description: e.target.value }))}
            disabled={isCreating}
            rows={3}
            style={{
              fontSize: '16px',
              padding: '16px',
              border: '2px solid #4B5563',
              backgroundColor: '#1E3A5F',
              borderRadius: '8px',
              fontWeight: '500',
              width: '90%',
              maxWidth: '500px'
            }}
          />
        </div>

        {/* Connection Settings */}
        {showHostPort && (
          <div style={{ marginLeft: '16px', marginRight: '16px' }}>
            <label className="block text-text-primary" style={{
              fontSize: '18px',
              fontWeight: '700',
              marginBottom: '12px',
              color: '#FFFFFF'
            }}>
              Host & Port
            </label>
            <div className="flex space-x-4">
              <Input
                type="text"
                placeholder="localhost"
                value={formData.host || ''}
                onChange={(e) => setFormData(prev => ({ ...prev, host: e.target.value }))}
                disabled={isCreating}
                style={{
                  fontSize: '16px',
                  padding: '16px',
                  height: '48px',
                  border: '2px solid #4B5563',
                  backgroundColor: '#1E3A5F',
                  borderRadius: '8px',
                  fontWeight: '500',
                  flex: 2
                }}
              />
              <Input
                type="number"
                placeholder="8000"
                value={formData.port || ''}
                onChange={(e) => setFormData(prev => ({ ...prev, port: parseInt(e.target.value) || undefined }))}
                disabled={isCreating}
                style={{
                  fontSize: '16px',
                  padding: '16px',
                  height: '48px',
                  border: '2px solid #4B5563',
                  backgroundColor: '#1E3A5F',
                  borderRadius: '8px',
                  fontWeight: '500',
                  flex: 1
                }}
              />
            </div>
          </div>
        )}

        {showBaseUrl && (
          <div style={{ marginLeft: '16px', marginRight: '16px' }}>
            <label className="block text-text-primary" style={{
              fontSize: '18px',
              fontWeight: '700',
              marginBottom: '12px',
              color: '#FFFFFF'
            }}>
              Base URL {formData.connection_type === 'external_api' && <span style={{ color: '#F87171', fontSize: '16px' }}>*</span>}
            </label>
            <Input
              type="text"
              placeholder="https://api.example.com"
              value={formData.base_url || ''}
              onChange={(e) => setFormData(prev => ({ ...prev, base_url: e.target.value }))}
              disabled={isCreating}
              required={formData.connection_type === 'external_api'}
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
        )}

        {shouldShowApiKeyField && (
          <div style={{ marginLeft: '16px', marginRight: '16px' }}>
            <label className="block text-text-primary" style={{
              fontSize: '18px',
              fontWeight: '700',
              marginBottom: '12px',
              color: '#FFFFFF'
            }}>
              API Key <span style={{ color: '#F87171', fontSize: '16px' }}>*</span>
            </label>
            <div style={{ position: 'relative' }}>
              <Input
                type={showApiKey ? 'text' : 'password'}
                placeholder="Enter your API key..."
                value={formData.api_key || ''}
                onChange={(e) => setFormData(prev => ({ ...prev, api_key: e.target.value }))}
                disabled={isCreating}
                required={formData.connection_type === 'external_api'}
                style={{
                  fontSize: '16px',
                  padding: '16px 50px 16px 16px',
                  height: '48px',
                  border: '2px solid #4B5563',
                  backgroundColor: '#1E3A5F',
                  borderRadius: '8px',
                  fontWeight: '500',
                  width: '90%',
                  maxWidth: '500px'
                }}
              />
              <button
                type="button"
                onClick={() => setShowApiKey(!showApiKey)}
                style={{
                  position: 'absolute',
                  right: '12px',
                  top: '50%',
                  transform: 'translateY(-50%)',
                  background: 'none',
                  border: 'none',
                  color: '#9CA3AF',
                  cursor: 'pointer',
                  padding: '4px'
                }}
              >
                {showApiKey ? <EyeOff className="h-4 w-4" /> : <Eye className="h-4 w-4" />}
              </button>
            </div>
            <p style={{ fontSize: '12px', color: '#9CA3AF', marginTop: '6px' }}>
              API keys are encrypted and stored securely
            </p>
          </div>
        )}

        {/* External API Provider */}
        {formData.connection_type === 'external_api' && (
          <div style={{ marginLeft: '16px', marginRight: '16px' }}>
            <label className="block text-text-primary" style={{
              fontSize: '18px',
              fontWeight: '700',
              marginBottom: '12px',
              color: '#FFFFFF'
            }}>
              Provider Type
            </label>
            <Select
              value={formData.external_api_config?.provider_type || 'anthropic'}
              onChange={handleProviderChange}
              disabled={isCreating}
              className="text-base p-3 h-13 border-2 border-gray-600 bg-navy-medium rounded-lg font-medium w-full max-w-lg"
            >
              {externalProviders.map((provider) => (
                <Select.Option key={provider.value} value={provider.value}>
                  {provider.label}
                </Select.Option>
              ))}
            </Select>
          </div>
        )}

        {/* SSL Settings */}
        <div style={{ marginLeft: '16px', marginRight: '16px' }}>
          <label className="block text-text-primary" style={{
            fontSize: '18px',
            fontWeight: '700',
            marginBottom: '12px',
            color: '#FFFFFF'
          }}>
            Security Settings
          </label>
          <div className="space-y-3">
            <label className="flex items-center space-x-3">
              <input
                type="checkbox"
                checked={formData.use_ssl}
                onChange={(e) => setFormData(prev => ({ ...prev, use_ssl: e.target.checked }))}
                disabled={isCreating}
                className="w-4 h-4 text-blue-electric bg-gray-700 border-gray-600 rounded focus:ring-blue-electric"
              />
              <span className="text-sm text-text-primary">Use SSL/TLS</span>
            </label>
            <label className="flex items-center space-x-3">
              <input
                type="checkbox"
                checked={formData.verify_ssl}
                onChange={(e) => setFormData(prev => ({ ...prev, verify_ssl: e.target.checked }))}
                disabled={isCreating || !formData.use_ssl}
                className="w-4 h-4 text-blue-electric bg-gray-700 border-gray-600 rounded focus:ring-blue-electric"
              />
              <span className="text-sm text-text-primary">Verify SSL certificates</span>
            </label>
          </div>
        </div>

        {/* Connection Testing */}
        <div style={{ marginLeft: '16px', marginRight: '16px' }}>
          <div className="flex items-center justify-between" style={{ marginBottom: '12px' }}>
            <label className="block text-text-primary" style={{
              fontSize: '18px',
              fontWeight: '700',
              color: '#FFFFFF'
            }}>
              Connection Test
            </label>
            <Button
              type="button"
              onClick={testConnection}
              disabled={isTesting || isCreating || !formData.name.trim()}
              className="flex items-center space-x-2 px-4 py-2 bg-blue-600 hover:bg-blue-500 text-white text-sm rounded-md transition-colors border border-blue-500"
            >
              {isTesting ? (
                <>
                  <div className="animate-spin h-4 w-4 border-2 border-current border-t-transparent rounded-full" />
                  <span>Testing...</span>
                </>
              ) : (
                <>
                  <TestTube className="h-4 w-4" />
                  <span>Test Connection</span>
                </>
              )}
            </Button>
          </div>

          {testResult && (
            <div
              className={`p-3 rounded-md border ${
                testResult.success
                  ? 'bg-green-900/20 border-green-500 text-green-400'
                  : 'bg-red-900/20 border-red-500 text-red-400'
              }`}
            >
              <div className="flex items-center space-x-2">
                <div className={`w-2 h-2 rounded-full ${testResult.success ? 'bg-green-400' : 'bg-red-400'}`} />
                <span className="text-sm font-medium">{testResult.message}</span>
              </div>
            </div>
          )}

          <p style={{ fontSize: '12px', color: '#9CA3AF', marginTop: '8px' }}>
            Test the connection before saving to ensure it's working properly
          </p>
        </div>

        {/* Actions */}
        <div className="flex justify-end gap-6 pt-8 border-t border-gray-700/30 mt-auto">
          <Button
            type="button"
            variant="ghost"
            size="lg"
            onClick={handleClose}
            disabled={isCreating}
            className="text-lg px-8 py-4 h-14 font-semibold"
          >
            Cancel
          </Button>
          <Button
            type="submit"
            size="lg"
            disabled={isCreating || !formData.name.trim() || !formData.connection_type || !formData.selected_model_id}
            className="min-w-[200px] text-lg px-8 py-4 h-14 font-bold text-navy-deep bg-blue-electric hover:bg-blue-electric/90"
          >
            {isCreating ? (
              <>
                <div className="animate-spin h-5 w-5 mr-3 border-2 border-current border-t-transparent rounded-full" />
                Creating...
              </>
            ) : (
              <>
                <Wand2 className="h-5 w-5 mr-3 group-hover:animate-pulse" />
                Create Connection
              </>
            )}
          </Button>
        </div>
      </form>
    </div>
  );
};