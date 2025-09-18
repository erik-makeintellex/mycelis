/**
 * Create Agent Persona page for guided persona creation workflow.
 *
 * Provides a dedicated, form-based interface for creating new agent personas
 * using the standardized base template. Implements Phase U.1 requirements by
 * offering a focused creation experience with pre-populated template data
 * and validation for all required fields.
 *
 * Key Features:
 * - Base template pre-population from /api/v1/agent-personas/template endpoint
 * - Structured form with validation and error handling
 * - XML-structured system prompt with communication protocol guidance
 * - Tool selection and configuration interface
 * - Provider and model selection with defaults
 * - Category and tag management for organization
 * - Success/error feedback and navigation
 *
 * @returns {JSX.Element} Complete persona creation interface
 */

import React, { useState, useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import {
  ArrowLeftIcon,
  PlusIcon,
  CpuChipIcon,
  ExclamationTriangleIcon,
  CheckCircleIcon
} from '@heroicons/react/24/outline';
import { agentPersonasApi, type BasePersonaTemplate, type CreateAgentPersonaRequest } from '../services/agentPersonas';

export const CreateAgentPersona: React.FC = () => {
  const navigate = useNavigate();
  const [template, setTemplate] = useState<BasePersonaTemplate | null>(null);
  const [isLoadingTemplate, setIsLoadingTemplate] = useState(true);
  const [templateError, setTemplateError] = useState<string | null>(null);
  const [isSubmitting, setIsSubmitting] = useState(false);
  const [submitError, setSubmitError] = useState<string | null>(null);
  const [submitSuccess, setSubmitSuccess] = useState(false);

  // Form state
  const [formData, setFormData] = useState<CreateAgentPersonaRequest>({
    name: '',
    description: '',
    system_prompt: '',
    allowed_tools: [],
    default_provider: 'ollama',
    default_model: 'llama3.1:latest',
    category: '',
    is_active: true
  });

  // Load template on mount
  useEffect(() => {
    loadTemplate();
  }, []);

  const loadTemplate = async () => {
    try {
      setIsLoadingTemplate(true);
      setTemplateError(null);

      const templateData = await agentPersonasApi.getBasePersonaTemplate();
      setTemplate(templateData);

      // Pre-populate form with template data
      setFormData(prev => ({
        ...prev,
        system_prompt: templateData.system_prompt,
        allowed_tools: templateData.allowed_tools,
        default_provider: templateData.default_provider,
        default_model: templateData.default_model,
        category: templateData.category || ''
      }));
    } catch (error) {
      console.error('Failed to load template:', error);
      setTemplateError('Failed to load persona template. Please try again.');
    } finally {
      setIsLoadingTemplate(false);
    }
  };

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();

    if (!formData.name.trim()) {
      setSubmitError('Persona name is required');
      return;
    }

    if (!formData.system_prompt.trim()) {
      setSubmitError('System prompt is required');
      return;
    }

    try {
      setIsSubmitting(true);
      setSubmitError(null);
      setSubmitSuccess(false);

      await agentPersonasApi.createPersona(formData);

      setSubmitSuccess(true);
      setTimeout(() => {
        navigate('/agent-personas');
      }, 2000);
    } catch (error: any) {
      console.error('Failed to create persona:', error);
      setSubmitError(
        error.response?.data?.message ||
        'Failed to create persona. Please check your input and try again.'
      );
    } finally {
      setIsSubmitting(false);
    }
  };

  const handleInputChange = (field: keyof CreateAgentPersonaRequest, value: any) => {
    setFormData(prev => ({
      ...prev,
      [field]: value
    }));
    setSubmitError(null);
  };

  const addTool = () => {
    const toolName = prompt('Enter tool name:');
    if (toolName && !formData.allowed_tools?.includes(toolName)) {
      handleInputChange('allowed_tools', [...(formData.allowed_tools || []), toolName]);
    }
  };

  const removeTool = (toolToRemove: string) => {
    handleInputChange('allowed_tools',
      formData.allowed_tools?.filter(tool => tool !== toolToRemove) || []
    );
  };

  if (isLoadingTemplate) {
    return (
      <div className="max-w-4xl mx-auto">
        <div className="card">
          <div className="flex items-center justify-center py-12">
            <div className="text-center">
              <CpuChipIcon className="w-6 h-6 text-blue-electric mx-auto mb-4" style={{ width: '24px', height: '24px', minWidth: '24px', minHeight: '24px' }} />
              <p className="text-primary">Loading persona template...</p>
            </div>
          </div>
        </div>
      </div>
    );
  }

  return (
    <div className="max-w-4xl mx-auto">
      {/* Header */}
      <div className="card mb-6">
        <div className="flex items-center gap-4 mb-4">
          <button
            onClick={() => navigate('/agent-personas')}
            className="btn btn-ghost"
            title="Back to Agent Personas"
          >
            <ArrowLeftIcon className="w-4 h-4" style={{ width: '16px', height: '16px', minWidth: '16px', minHeight: '16px' }} />
          </button>
          <div className="w-8 h-8 rounded-xl bg-blue-electric/20 flex items-center justify-center">
            <CpuChipIcon className="w-4 h-4 text-blue-electric" style={{ width: '16px', height: '16px', minWidth: '16px', minHeight: '16px' }} />
          </div>
          <div className="flex-1">
            <h1 className="text-2xl font-bold text-primary">Create New Agent Persona</h1>
            <p className="text-secondary">Configure a new AI agent with standardized communication protocols</p>
          </div>
        </div>

        {/* Template Error */}
        {templateError && (
          <div className="bg-red-500/10 border border-red-500/30 rounded-lg p-4 mb-4">
            <div className="flex items-start gap-3">
              <ExclamationTriangleIcon className="w-5 h-5 text-red-400 mt-0.5" style={{ width: '20px', height: '20px', minWidth: '20px', minHeight: '20px' }} />
              <div className="flex-1">
                <h3 className="font-semibold text-red-400 mb-1">Template Load Error</h3>
                <p className="text-sm text-secondary">{templateError}</p>
                <button
                  onClick={loadTemplate}
                  className="btn btn-sm btn-secondary mt-2"
                >
                  Retry
                </button>
              </div>
            </div>
          </div>
        )}

        {/* Success Message */}
        {submitSuccess && (
          <div className="bg-green-500/10 border border-green-500/30 rounded-lg p-4 mb-4">
            <div className="flex items-start gap-3">
              <CheckCircleIcon className="w-5 h-5 text-green-400 mt-0.5" style={{ width: '20px', height: '20px', minWidth: '20px', minHeight: '20px' }} />
              <div className="flex-1">
                <h3 className="font-semibold text-green-400 mb-1">Persona Created Successfully</h3>
                <p className="text-sm text-secondary">Redirecting to Agent Personas...</p>
              </div>
            </div>
          </div>
        )}
      </div>

      {/* Creation Form */}
      {template && (
        <form onSubmit={handleSubmit} className="space-y-6">
          {/* Basic Information */}
          <div className="card">
            <h2 className="text-lg font-semibold text-primary mb-4">Basic Information</h2>

            <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
              <div>
                <label className="block text-sm font-medium text-primary mb-2">
                  Persona Name *
                </label>
                <input
                  type="text"
                  value={formData.name}
                  onChange={(e) => handleInputChange('name', e.target.value)}
                  className="form-input"
                  placeholder="e.g., Financial Analysis Agent"
                  required
                />
              </div>

              <div>
                <label className="block text-sm font-medium text-primary mb-2">
                  Category
                </label>
                <select
                  value={formData.category}
                  onChange={(e) => handleInputChange('category', e.target.value)}
                  className="form-input"
                >
                  <option value="">Select Category</option>
                  <option value="financial">Financial</option>
                  <option value="research">Research</option>
                  <option value="writing">Writing</option>
                  <option value="analysis">Analysis</option>
                  <option value="creative">Creative</option>
                  <option value="technical">Technical</option>
                </select>
              </div>
            </div>

            <div className="mt-4">
              <label className="block text-sm font-medium text-primary mb-2">
                Description
              </label>
              <textarea
                value={formData.description}
                onChange={(e) => handleInputChange('description', e.target.value)}
                className="form-input"
                rows={3}
                placeholder="Describe the purpose and capabilities of this agent"
              />
            </div>
          </div>

          {/* System Prompt */}
          <div className="card">
            <h2 className="text-lg font-semibold text-primary mb-4">System Prompt</h2>
            <p className="text-sm text-secondary mb-4">
              The system prompt defines your agent's behavior and communication protocol.
              This template includes the standardized MYCELIS communication structure.
            </p>

            <textarea
              value={formData.system_prompt}
              onChange={(e) => handleInputChange('system_prompt', e.target.value)}
              className="form-input font-mono text-sm"
              rows={15}
              required
            />
          </div>

          {/* Tools Configuration */}
          <div className="card">
            <h2 className="text-lg font-semibold text-primary mb-4">Allowed Tools</h2>

            <div className="flex flex-wrap gap-2 mb-4">
              {formData.allowed_tools?.map((tool, index) => (
                <span
                  key={index}
                  className="inline-flex items-center gap-2 bg-blue-electric/20 text-blue-electric px-3 py-1 rounded-lg text-sm"
                >
                  {tool}
                  <button
                    type="button"
                    onClick={() => removeTool(tool)}
                    className="text-blue-electric/60 hover:text-blue-electric"
                  >
                    ×
                  </button>
                </span>
              ))}
            </div>

            <button
              type="button"
              onClick={addTool}
              className="btn btn-secondary"
            >
              <PlusIcon className="w-4 h-4" style={{ width: '16px', height: '16px', minWidth: '16px', minHeight: '16px' }} />
              Add Tool
            </button>
          </div>

          {/* AI Model Configuration */}
          <div className="card">
            <h2 className="text-lg font-semibold text-primary mb-4">AI Model Configuration</h2>

            <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
              <div>
                <label className="block text-sm font-medium text-primary mb-2">
                  Provider
                </label>
                <select
                  value={formData.default_provider}
                  onChange={(e) => handleInputChange('default_provider', e.target.value)}
                  className="form-input"
                >
                  <option value="ollama">Ollama</option>
                  <option value="openai">OpenAI</option>
                  <option value="anthropic">Anthropic</option>
                </select>
              </div>

              <div>
                <label className="block text-sm font-medium text-primary mb-2">
                  Model
                </label>
                <input
                  type="text"
                  value={formData.default_model}
                  onChange={(e) => handleInputChange('default_model', e.target.value)}
                  className="form-input"
                  placeholder="e.g., llama3.1:latest"
                />
              </div>
            </div>
          </div>

          {/* Submit Error */}
          {submitError && (
            <div className="bg-red-500/10 border border-red-500/30 rounded-lg p-4">
              <div className="flex items-start gap-3">
                <ExclamationTriangleIcon className="w-5 h-5 text-red-400 mt-0.5" style={{ width: '20px', height: '20px', minWidth: '20px', minHeight: '20px' }} />
                <div className="flex-1">
                  <h3 className="font-semibold text-red-400 mb-1">Creation Failed</h3>
                  <p className="text-sm text-secondary">{submitError}</p>
                </div>
              </div>
            </div>
          )}

          {/* Submit Actions */}
          <div className="card">
            <div className="flex items-center justify-between">
              <button
                type="button"
                onClick={() => navigate('/agent-personas')}
                className="btn btn-ghost"
              >
                Cancel
              </button>

              <button
                type="submit"
                disabled={isSubmitting || submitSuccess}
                className="btn btn-primary"
              >
                {isSubmitting ? 'Creating...' : 'Create Agent Persona'}
              </button>
            </div>
          </div>
        </form>
      )}
    </div>
  );
};