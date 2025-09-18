/**
 * Providers List - Display and manage configured external providers.
 */

import React from 'react';
import { TrashIcon, CheckCircleIcon, XCircleIcon } from '@heroicons/react/24/outline';
import { ExternalProvider } from '../../services/api/externalProvidersApi';

interface ProvidersListProps {
  providers: ExternalProvider[];
  onTest: (providerId: string) => void;
  onDelete: (providerId: string) => void;
  testingProvider: string | null;
}

const PROVIDER_TYPES = [
  { value: 'anthropic', label: 'Anthropic Claude' },
  { value: 'openai', label: 'OpenAI GPT' },
  { value: 'google', label: 'Google Gemini' },
  { value: 'azure_openai', label: 'Azure OpenAI' },
] as const;

export const ProvidersList: React.FC<ProvidersListProps> = ({
  providers,
  onTest,
  onDelete,
  testingProvider,
}) => {
  const getStatusIcon = (status: ExternalProvider['status']) => {
    switch (status) {
      case 'active':
        return <CheckCircleIcon className="w-5 h-5 text-green-500" style={{ width: '20px', height: '20px', minWidth: '20px', minHeight: '20px' }} />;
      case 'error':
        return <XCircleIcon className="w-5 h-5 text-red-500" style={{ width: '20px', height: '20px', minWidth: '20px', minHeight: '20px' }} />;
      default:
        return <div className="w-5 h-5 rounded-full bg-gray-400" />;
    }
  };

  const getProviderLabel = (providerType: string) => {
    return PROVIDER_TYPES.find(t => t.value === providerType)?.label || providerType;
  };

  return (
    <div className="bg-gray-800 rounded-lg border border-gray-700 overflow-hidden">
      <div className="px-6 py-4 border-b border-gray-700">
        <h2 className="text-lg font-semibold text-white">
          Configured Providers ({providers.length})
        </h2>
      </div>

      {providers.length === 0 ? (
        <div className="p-12 text-center">
          <div className="max-w-md mx-auto">
            <p className="text-lg text-gray-300 mb-3">No external providers configured</p>
            <p className="text-sm text-gray-400">
              Add your first external AI provider to enable additional models in your teams.
            </p>
          </div>
        </div>
      ) : (
        <div className="divide-y divide-gray-700">
          {providers.map((provider) => (
            <div key={provider.id} className="p-6 flex items-center justify-between">
              <div className="flex items-center space-x-4">
                {getStatusIcon(provider.status)}
                <div>
                  <h3 className="text-white font-medium">{provider.name}</h3>
                  <p className="text-gray-400 text-sm">
                    {getProviderLabel(provider.provider_type)}
                  </p>
                  <p className="text-gray-500 text-xs">
                    API Key: {provider.masked_api_key}
                  </p>
                </div>
              </div>

              <div className="flex items-center space-x-3">
                <button
                  onClick={() => onTest(provider.id)}
                  disabled={testingProvider === provider.id}
                  className="bg-blue-600 hover:bg-blue-700 disabled:bg-blue-800 text-white px-3 py-1 rounded text-sm"
                >
                  {testingProvider === provider.id ? 'Testing...' : 'Test'}
                </button>
                <button
                  onClick={() => onDelete(provider.id)}
                  className="bg-red-600 hover:bg-red-700 text-white p-2 rounded"
                >
                  <TrashIcon className="w-4 h-4" style={{ width: '16px', height: '16px', minWidth: '16px', minHeight: '16px' }} />
                </button>
              </div>
            </div>
          ))}
        </div>
      )}
    </div>
  );
};