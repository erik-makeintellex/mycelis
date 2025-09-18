/**
 * Connected Services - External AI Provider Management.
 *
 * This page provides a comprehensive interface for managing external AI provider
 * credentials and configurations. Users can add, view, test, and delete connections
 * to external services like Anthropic Claude, OpenAI GPT, and others.
 */

import React, { useState, useEffect } from 'react';
import { PlusIcon, ExclamationTriangleIcon } from '@heroicons/react/24/outline';
import { externalProvidersApi, ExternalProvider, CreateExternalProviderRequest } from '../services/api/externalProvidersApi';
import { AddProviderForm } from '../components/external/AddProviderForm';
import { ProvidersList } from '../components/external/ProvidersList';

export const ConnectedServices: React.FC = () => {
  const [providers, setProviders] = useState<ExternalProvider[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [showAddForm, setShowAddForm] = useState(false);
  const [testingProvider, setTestingProvider] = useState<string | null>(null);
  const [formData, setFormData] = useState<CreateExternalProviderRequest>({
    name: '',
    provider_type: 'anthropic',
    api_key: '',
    api_endpoint: '',
  });

  useEffect(() => {
    loadProviders();
  }, []);

  const loadProviders = async () => {
    try {
      setLoading(true);
      setError(null);
      const data = await externalProvidersApi.list();
      setProviders(data);
    } catch (err: any) {
      console.error('Error loading providers:', err);
      // If no providers exist, this is expected, show empty state instead of error
      if (err.response?.status === 500 || err.response?.data?.error?.message?.includes('Failed to retrieve')) {
        setProviders([]);
        setError(null);
      } else {
        setError('Failed to load external providers. Please try again.');
      }
    } finally {
      setLoading(false);
    }
  };

  const handleFormChange = (data: CreateExternalProviderRequest) => {
    setFormData(data);
  };

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();

    if (!formData.name || !formData.api_key) {
      setError('Name and API key are required');
      return;
    }

    try {
      setError(null);
      await externalProvidersApi.create(formData);

      // Reset form and refresh list
      setFormData({
        name: '',
        provider_type: 'anthropic',
        api_key: '',
        api_endpoint: '',
      });
      setShowAddForm(false);
      await loadProviders();
    } catch (err: any) {
      console.error('Error creating provider:', err);
      setError(err.response?.data?.detail || 'Failed to create provider. Please try again.');
    }
  };

  const handleCancel = () => {
    setShowAddForm(false);
    setFormData({
      name: '',
      provider_type: 'anthropic',
      api_key: '',
      api_endpoint: '',
    });
    setError(null);
  };

  const handleTest = async (providerId: string) => {
    try {
      setTestingProvider(providerId);
      setError(null);
      await externalProvidersApi.test(providerId);

      // Refresh the provider list to get updated status
      await loadProviders();
    } catch (err: any) {
      console.error('Error testing provider:', err);
      setError(err.response?.data?.detail || 'Failed to test provider connection.');
    } finally {
      setTestingProvider(null);
    }
  };

  const handleDelete = async (providerId: string) => {
    if (!confirm('Are you sure you want to delete this provider? This action cannot be undone.')) {
      return;
    }

    try {
      setError(null);
      await externalProvidersApi.delete(providerId);
      await loadProviders();
    } catch (err: any) {
      console.error('Error deleting provider:', err);
      setError(err.response?.data?.detail || 'Failed to delete provider. Please try again.');
    }
  };

  if (loading) {
    return (
      <div className="min-h-screen bg-gradient-to-br from-slate-900 via-blue-900 to-slate-900 p-8">
        <div className="max-w-6xl mx-auto">
          <div className="text-center py-12">
            <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-blue-400 mx-auto"></div>
            <p className="text-gray-300 mt-4">Loading external providers...</p>
          </div>
        </div>
      </div>
    );
  }

  return (
    <div className="min-h-screen bg-gradient-to-br from-slate-900 via-blue-900 to-slate-900 p-8">
      <div className="max-w-6xl mx-auto">
        {/* Header */}
        <div className="mb-8">
          <h1 className="text-3xl font-bold text-white mb-4">Connected Services</h1>
          <p className="text-gray-300 text-lg">
            Manage external AI provider API keys and connections. Configure providers to enable
            external AI models in your teams.
          </p>
        </div>

        {/* Error Display */}
        {error && (
          <div className="mb-6 bg-red-900/20 border border-red-500/50 rounded-lg p-4 flex items-center space-x-3">
            <ExclamationTriangleIcon className="w-6 h-6 text-red-400 flex-shrink-0" style={{ width: '24px', height: '24px', minWidth: '24px', minHeight: '24px' }} />
            <p className="text-red-300">{error}</p>
          </div>
        )}

        {/* Add Provider Button */}
        {!showAddForm && (
          <div className="mb-6">
            <button
              onClick={() => setShowAddForm(true)}
              className="bg-blue-600 hover:bg-blue-700 text-white px-6 py-3 rounded-lg flex items-center space-x-2"
            >
              <PlusIcon className="w-5 h-5" style={{ width: '20px', height: '20px', minWidth: '20px', minHeight: '20px' }} />
              <span>Add External Provider</span>
            </button>
          </div>
        )}

        {/* Add Provider Form */}
        {showAddForm && (
          <AddProviderForm
            formData={formData}
            onFormChange={handleFormChange}
            onSubmit={handleSubmit}
            onCancel={handleCancel}
          />
        )}

        {/* Providers List */}
        <ProvidersList
          providers={providers}
          onTest={handleTest}
          onDelete={handleDelete}
          testingProvider={testingProvider}
        />

        {/* Usage Information */}
        <div className="mt-8 bg-blue-900/20 border border-blue-500/30 rounded-lg p-6">
          <h3 className="text-lg font-semibold text-white mb-3">How to Use External Providers</h3>
          <div className="text-gray-300 space-y-2">
            <p>• Configure your API keys for external AI providers like Anthropic Claude, OpenAI GPT, etc.</p>
            <p>• Test connections to ensure your API keys are valid and working.</p>
            <p>• Use these providers when creating AI teams to access external models.</p>
            <p>• Monitor provider status and manage credentials from this dashboard.</p>
          </div>
        </div>
      </div>
    </div>
  );
};