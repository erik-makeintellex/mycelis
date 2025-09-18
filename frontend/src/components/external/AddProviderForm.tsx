/**
 * Add Provider Form - Form component for adding new external AI providers.
 */

import React from 'react';
import { CreateExternalProviderRequest } from '../../services/api/externalProvidersApi';

interface AddProviderFormProps {
  formData: CreateExternalProviderRequest;
  onFormChange: (data: CreateExternalProviderRequest) => void;
  onSubmit: (e: React.FormEvent) => void;
  onCancel: () => void;
}

const PROVIDER_TYPES = [
  { value: 'anthropic', label: 'Anthropic Claude', description: 'Claude 3.5 Sonnet, Haiku, and other models' },
  { value: 'openai', label: 'OpenAI GPT', description: 'GPT-4, GPT-3.5 Turbo, and other models' },
  { value: 'google', label: 'Google Gemini', description: 'Gemini Pro and other Google AI models' },
  { value: 'azure_openai', label: 'Azure OpenAI', description: 'OpenAI models via Azure' },
] as const;

export const AddProviderForm: React.FC<AddProviderFormProps> = ({
  formData,
  onFormChange,
  onSubmit,
  onCancel,
}) => {
  return (
    <div className="mb-8 bg-gray-800 rounded-lg p-6 border border-gray-700">
      <h2 className="text-xl font-semibold text-white mb-4">Add New Provider</h2>
      <form onSubmit={onSubmit} className="space-y-4">
        <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
          <div>
            <label className="block text-sm font-medium text-gray-300 mb-2">
              Provider Type
            </label>
            <select
              value={formData.provider_type}
              onChange={(e) => onFormChange({
                ...formData,
                provider_type: e.target.value as any
              })}
              className="w-full bg-gray-700 border border-gray-600 text-white rounded-lg px-3 py-2"
            >
              {PROVIDER_TYPES.map((type) => (
                <option key={type.value} value={type.value}>
                  {type.label}
                </option>
              ))}
            </select>
          </div>

          <div>
            <label className="block text-sm font-medium text-gray-300 mb-2">
              Display Name
            </label>
            <input
              type="text"
              value={formData.name}
              onChange={(e) => onFormChange({
                ...formData,
                name: e.target.value
              })}
              placeholder="My Anthropic Claude"
              className="w-full bg-gray-700 border border-gray-600 text-white rounded-lg px-3 py-2"
              required
            />
          </div>
        </div>

        <div>
          <label className="block text-sm font-medium text-gray-300 mb-2">
            API Key
          </label>
          <input
            type="password"
            value={formData.api_key}
            onChange={(e) => onFormChange({
              ...formData,
              api_key: e.target.value
            })}
            placeholder="sk-ant-..."
            className="w-full bg-gray-700 border border-gray-600 text-white rounded-lg px-3 py-2"
            required
          />
        </div>

        <div>
          <label className="block text-sm font-medium text-gray-300 mb-2">
            API Endpoint (Optional)
          </label>
          <input
            type="url"
            value={formData.api_endpoint}
            onChange={(e) => onFormChange({
              ...formData,
              api_endpoint: e.target.value
            })}
            placeholder="https://api.anthropic.com/v1/messages"
            className="w-full bg-gray-700 border border-gray-600 text-white rounded-lg px-3 py-2"
          />
        </div>

        <div className="flex space-x-3">
          <button
            type="submit"
            className="bg-green-600 hover:bg-green-700 text-white px-4 py-2 rounded-lg"
          >
            Add Provider
          </button>
          <button
            type="button"
            onClick={onCancel}
            className="bg-gray-600 hover:bg-gray-700 text-white px-4 py-2 rounded-lg"
          >
            Cancel
          </button>
        </div>
      </form>
    </div>
  );
};