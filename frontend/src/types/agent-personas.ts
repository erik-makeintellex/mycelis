/**
 * TypeScript interfaces for Agent Personas
 * Prepared for backend API integration
 */

export interface AgentPersona {
  id: string;
  name: string;
  category: AgentCategory;
  description: string;
  capabilities: string[];
  tools: string[];
  status: AgentStatus;
  lastUpdated: string;
  createdBy?: string;
  isCustom?: boolean;
}

export type AgentCategory =
  | 'Research'
  | 'Content'
  | 'Analysis'
  | 'Orchestration'
  | 'Custom';

export type AgentStatus = 'Active' | 'Inactive' | 'Draft';

export type CategoryId =
  | 'all'
  | 'research'
  | 'content'
  | 'orchestration'
  | 'custom';

export interface Category {
  id: CategoryId;
  name: string;
  description: string;
  icon: string; // Icon component name
}

export interface CreateAgentRequest {
  name: string;
  category: string;
  purpose: string;
}

export interface CreateAgentResponse {
  id: string;
  name: string;
  category: AgentCategory;
  description: string;
  capabilities: string[];
  tools: string[];
  status: AgentStatus;
  createdAt: string;
}

export interface UpdateAgentRequest {
  name?: string;
  description?: string;
  capabilities?: string[];
  tools?: string[];
  status?: AgentStatus;
}

export interface AgentPersonasResponse {
  personas: AgentPersona[];
  total: number;
  page: number;
  limit: number;
}

export interface AgentPersonaFilters {
  category?: CategoryId;
  status?: AgentStatus;
  search?: string;
  isCustom?: boolean;
}

// API endpoints structure for future reference
export const API_ENDPOINTS = {
  GET_PERSONAS: '/api/v1/agent-personas',
  CREATE_PERSONA: '/api/v1/agent-personas/generate',
  UPDATE_PERSONA: (id: string) => `/api/v1/agent-personas/${id}`,
  DELETE_PERSONA: (id: string) => `/api/v1/agent-personas/${id}`,
  GET_PERSONA: (id: string) => `/api/v1/agent-personas/${id}`,
} as const;