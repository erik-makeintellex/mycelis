/**
 * Backend Connections API Service
 *
 * Provides API calls for managing backend connections including CRUD operations,
 * health checks, and connection testing.
 */

import axios from 'axios';

const API_BASE_URL = import.meta.env.VITE_API_BASE_URL || 'http://localhost:8000';
const api = axios.create({
  baseURL: `${API_BASE_URL}/api/v1/backend-connections`,
  headers: {
    'Content-Type': 'application/json',
  },
});

export interface BackendConnection {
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

export interface CreateBackendConnectionRequest {
  name: string;
  description?: string;
  connection_type: 'vllm' | 'ollama' | 'lm_studio' | 'external_api';
  host?: string;
  port?: number;
  base_url?: string;
  selected_model_id?: string;
  is_active?: boolean;
}

export interface UpdateBackendConnectionRequest {
  name?: string;
  description?: string;
  host?: string;
  port?: number;
  base_url?: string;
  selected_model_id?: string;
  is_active?: boolean;
}

export interface BackendConnectionListResponse {
  connections: BackendConnection[];
  total: number;
  page: number;
  page_size: number;
}

export interface TestConnectionResponse {
  success: boolean;
  response_time_ms: number;
  status: 'healthy' | 'degraded' | 'down';
  error_message?: string;
  available_models?: Array<{
    model_id: string;
    display_name: string;
    context_length?: number;
    capabilities: string[];
  }>;
}

class BackendConnectionsApi {
  /**
   * Get all backend connections
   */
  async getConnections(params?: {
    skip?: number;
    limit?: number;
    connection_type?: string;
    is_active?: boolean;
  }): Promise<BackendConnectionListResponse> {
    const response = await api.get('/', { params });
    return response.data;
  }

  /**
   * Get a specific backend connection by ID
   */
  async getConnection(connectionId: string): Promise<BackendConnection> {
    const response = await api.get(`/${connectionId}`);
    return response.data;
  }

  /**
   * Create a new backend connection
   */
  async createConnection(connectionData: CreateBackendConnectionRequest): Promise<BackendConnection> {
    const response = await api.post('/', connectionData);
    return response.data;
  }

  /**
   * Update an existing backend connection
   */
  async updateConnection(
    connectionId: string,
    updateData: UpdateBackendConnectionRequest
  ): Promise<BackendConnection> {
    const response = await api.put(`/${connectionId}`, updateData);
    return response.data;
  }

  /**
   * Delete a backend connection
   */
  async deleteConnection(connectionId: string): Promise<void> {
    await api.delete(`/${connectionId}`);
  }

  /**
   * Test a backend connection
   */
  async testConnection(connectionId: string, testMessage?: string): Promise<TestConnectionResponse> {
    const response = await api.post(`/${connectionId}/test`, {
      message: testMessage || 'Hello, this is a test message.'
    });
    return response.data;
  }

  /**
   * Get health status of a connection
   */
  async getConnectionHealth(connectionId: string): Promise<{
    connection_id: string;
    status: 'healthy' | 'degraded' | 'down' | 'unknown';
    response_time_ms?: number;
    available_models: number;
    error_message?: string;
    checked_at: string;
  }> {
    const response = await api.get(`/${connectionId}/health`);
    return response.data;
  }

  /**
   * Get supported connection types
   */
  async getSupportedTypes(): Promise<string[]> {
    const response = await api.get('/types/supported');
    return response.data;
  }

  /**
   * Get connection templates
   */
  async getConnectionTemplates(): Promise<Array<{
    name: string;
    connection_type: string;
    category: string;
    description: string;
    default_config: any;
  }>> {
    const response = await api.get('/templates');
    return response.data;
  }
}

export const backendConnectionsApi = new BackendConnectionsApi();
export default backendConnectionsApi;