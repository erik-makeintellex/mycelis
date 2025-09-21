/**
 * Agent Personas API client for managing AI agent configurations and performance.
 *
 * Provides comprehensive CRUD operations for agent personas, tool definitions,
 * and performance metrics. Supports the Four Pillars architecture by enabling
 * dynamic agent configuration and orchestration through a centralized persona
 * management system.
 *
 * Key Features:
 * - Full CRUD operations for agent persona lifecycle management
 * - Performance metrics tracking and analysis for persona optimization
 * - Tool definition management and availability checking
 * - Advanced filtering, searching, and pagination support
 * - Type-safe interfaces matching backend agent persona schemas
 * - Request correlation and error handling for debugging
 *
 * Agent personas define the behavior, capabilities, and configuration of AI
 * agents, including system prompts, allowed tools, AI model preferences,
 * and metadata for specialized workflow execution.
 */

import axios from 'axios';

// API Configuration
const API_BASE_URL = (import.meta.env?.VITE_API_URL as string) || 'http://localhost:8000';
const API_VERSION = '/api/v1';

// Create axios instance for Agent Personas API
const agentPersonasClient = axios.create({
  baseURL: `${API_BASE_URL}${API_VERSION}`,
  timeout: 30000,
  headers: {
    'Content-Type': 'application/json',
  },
});

// Request interceptor for logging and correlation IDs
agentPersonasClient.interceptors.request.use(
  (config) => {
    const correlationId = crypto.randomUUID();
    config.headers['x-correlation-id'] = correlationId;
    return config;
  },
  (error) => Promise.reject(error)
);

// Response interceptor for error handling
agentPersonasClient.interceptors.response.use(
  (response) => response,
  (error) => {
    console.error('[Agent Personas API Error]', {
      status: error.response?.status,
      data: error.response?.data,
    });
    return Promise.reject(error);
  }
);

/**
 * Agent Persona Types
 */
export interface AgentPersona {
  persona_id: string;
  name: string;
  system_prompt: string;
  allowed_tools: string[];
  default_provider: string;
  default_model: string;
  category?: string;
  description?: string;
  is_active: boolean;
  created_at: string;
  backend_connection_id?: string;
  updated_at: string;
  created_by?: string;
  metadata?: Record<string, any>;
}

export interface CreateAgentPersonaRequest {
  name: string;
  system_prompt: string;
  allowed_tools?: string[];
  default_provider?: string;
  default_model?: string;
  category?: string;
  description?: string;
  is_active?: boolean;
  metadata?: Record<string, any>;
}

export interface UpdateAgentPersonaRequest {
  name?: string;
  system_prompt?: string;
  allowed_tools?: string[];
  default_provider?: string;
  default_model?: string;
  category?: string;
  description?: string;
  is_active?: boolean;
  metadata?: Record<string, any>;
}

export interface AgentPersonaListResponse {
  personas: AgentPersona[];
  total: number;
  limit: number;
  offset: number;
  has_more: boolean;
}

export interface AgentPersonaListParams {
  limit?: number;
  offset?: number;
  category?: string;
  is_active?: boolean;
  search?: string;
  sort_by?: 'name' | 'created_at' | 'usage_count' | 'last_used_at';
  sort_order?: 'asc' | 'desc';
}

export interface ToolDefinition {
  tool_id: string;
  name: string;
  description: string;
  schema: Record<string, any>;
  category: string;
  is_available: boolean;
  created_at: string;
  updated_at: string;
}

export interface ToolDefinitionListResponse {
  tools: ToolDefinition[];
  total: number;
}

export interface PersonaPerformanceMetrics {
  persona_id: string;
  total_executions: number;
  successful_executions: number;
  failed_executions: number;
  average_execution_time: number;
  total_tokens_used: number;
  most_used_tools: string[];
  last_execution_at?: string;
  success_rate: number;
}

export interface BasePersonaTemplate {
  name: string;
  description: string;
  system_prompt: string;
  allowed_tools: string[];
  default_provider: string;
  default_model: string;
  model_parameters: Record<string, any>;
  category: string | null;
  tags: string[];
}

/**
 * Agent Personas API Services
 */
export const agentPersonasApi = {
  /**
   * List all agent personas with filtering and pagination
   */
  async listPersonas(params: AgentPersonaListParams = {}): Promise<AgentPersonaListResponse> {
    const response = await agentPersonasClient.get<AgentPersonaListResponse>(
      '/agent-personas',
      { params }
    );
    return response.data;
  },

  /**
   * Get a specific agent persona by ID
   */
  async getPersona(personaId: string): Promise<AgentPersona> {
    const response = await agentPersonasClient.get<AgentPersona>(
      `/agent-personas/${personaId}`
    );
    return response.data;
  },

  /**
   * Create a new agent persona
   */
  async createPersona(request: CreateAgentPersonaRequest): Promise<AgentPersona> {
    const response = await agentPersonasClient.post<AgentPersona>(
      '/agent-personas',
      request
    );
    return response.data;
  },

  /**
   * Update an existing agent persona
   */
  async updatePersona(
    personaId: string, 
    request: UpdateAgentPersonaRequest
  ): Promise<AgentPersona> {
    const response = await agentPersonasClient.put<AgentPersona>(
      `/agent-personas/${personaId}`,
      request
    );
    return response.data;
  },

  /**
   * Delete an agent persona
   */
  async deletePersona(personaId: string): Promise<{ message: string; persona_id: string }> {
    const response = await agentPersonasClient.delete(
      `/agent-personas/${personaId}`
    );
    return response.data;
  },

  /**
   * Get performance metrics for a persona
   */
  async getPersonaPerformance(personaId: string): Promise<PersonaPerformanceMetrics> {
    const response = await agentPersonasClient.get<PersonaPerformanceMetrics>(
      `/agent-personas/${personaId}/performance`
    );
    return response.data;
  },

  /**
   * List all available tool definitions
   */
  async listToolDefinitions(): Promise<ToolDefinitionListResponse> {
    const response = await agentPersonasClient.get<ToolDefinitionListResponse>(
      '/tool-definitions'
    );
    return response.data;
  },

  /**
   * Get base persona template for creating new agents
   */
  async getBasePersonaTemplate(): Promise<BasePersonaTemplate> {
    const response = await agentPersonasClient.get<BasePersonaTemplate>(
      '/agent-personas/template'
    );
    return response.data;
  },
};

export default agentPersonasApi;