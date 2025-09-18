/**
 * External Providers API - Type-safe client for external AI provider management.
 *
 * This service provides a comprehensive API client for managing external AI providers
 * and their credentials, implementing the Phase S.1 External Gateway API contract.
 * It supports CRUD operations for providers, credential testing, and team composition.
 */

import { apiClient } from './apiClient';

/**
 * External provider configuration and status
 */
export interface ExternalProvider {
  id: string;
  name: string;
  provider_type: 'anthropic' | 'openai' | 'google' | 'azure_openai';
  api_endpoint: string;
  masked_api_key: string;
  models: string[];
  status: 'active' | 'inactive' | 'error';
  last_tested?: string;
  created_at: string;
  updated_at: string;
}

/**
 * Request payload for creating a new external provider
 */
export interface CreateExternalProviderRequest {
  name: string;
  provider_type: 'anthropic' | 'openai' | 'google' | 'azure_openai';
  api_key: string;
  api_endpoint?: string;
}

/**
 * Request payload for updating an external provider
 */
export interface UpdateExternalProviderRequest {
  name?: string;
  api_key?: string;
  status?: 'active' | 'inactive';
}

/**
 * Test connection response
 */
export interface TestConnectionResponse {
  status: 'success' | 'error';
  response_time_ms: number;
  test_message: string;
}

/**
 * External Providers API client
 */
export const externalProvidersApi = {
  /**
   * Get all configured external providers
   */
  async list(): Promise<ExternalProvider[]> {
    const response = await apiClient.get('/external-providers');
    return response.data;
  },

  /**
   * Get a specific external provider by ID
   */
  async get(providerId: string): Promise<ExternalProvider> {
    const response = await apiClient.get(`/external-providers/${providerId}`);
    return response.data;
  },

  /**
   * Create a new external provider
   */
  async create(provider: CreateExternalProviderRequest): Promise<ExternalProvider> {
    const response = await apiClient.post('/external-providers', provider);
    return response.data;
  },

  /**
   * Update an existing external provider
   */
  async update(providerId: string, updates: UpdateExternalProviderRequest): Promise<ExternalProvider> {
    const response = await apiClient.put(`/external-providers/${providerId}`, updates);
    return response.data;
  },

  /**
   * Delete an external provider
   */
  async delete(providerId: string): Promise<void> {
    await apiClient.delete(`/external-providers/${providerId}`);
  },

  /**
   * Test connection to an external provider
   */
  async test(providerId: string): Promise<TestConnectionResponse> {
    const response = await apiClient.post(`/external-providers/${providerId}/test`);
    return response.data;
  },
};