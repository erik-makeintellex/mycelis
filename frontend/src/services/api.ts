/**
 * MYCELIS Platform API Client
 * Type-safe service layer for backend communication
 */

import axios, { AxiosResponse, AxiosError } from 'axios';
import type {
  HealthStatus,
  DetailedHealthResponse,
  ComponentStatus,
  AIModelsComponentStatus,
  TeamDeploymentRequest,
  TeamResponse,
  TeamStatus,
  TeamListResponse,
  TeamListParams,
  TaskCreateRequest,
  TaskCreateResponse,
  TaskStatusInfo,
  TaskResult,
  TaskListResponse,
  TaskListParams,
  ApiError,
} from './types';

// API Configuration
const API_BASE_URL = (import.meta.env?.VITE_API_URL as string) || 'http://localhost:9000';
const API_VERSION = '/api/v1';

// Create axios instance with default configuration
const apiClient = axios.create({
  baseURL: `${API_BASE_URL}${API_VERSION}`,
  timeout: 30000,
  headers: {
    'Content-Type': 'application/json',
  },
});

// Request interceptor for logging and correlation IDs
apiClient.interceptors.request.use(
  (config) => {
    // Add correlation ID for request tracking
    const correlationId = crypto.randomUUID();
    config.headers['x-correlation-id'] = correlationId;
    
    console.log(`[API Request] ${config.method?.toUpperCase()} ${config.url}`, {
      correlationId,
      data: config.data,
    });
    
    return config;
  },
  (error) => {
    console.error('[API Request Error]', error);
    return Promise.reject(error);
  }
);

// Response interceptor for error handling
apiClient.interceptors.response.use(
  (response: AxiosResponse) => {
    console.log(`[API Response] ${response.status} ${response.config.url}`, {
      correlationId: response.config.headers['x-correlation-id'],
    });
    return response;
  },
  (error: AxiosError<ApiError>) => {
    console.error('[API Response Error]', {
      status: error.response?.status,
      data: error.response?.data,
      correlationId: error.config?.headers?.['x-correlation-id'],
    });
    
    // Transform API errors to consistent format
    if (error.response?.data) {
      const apiError: ApiError = {
        detail: error.response.data.detail || 'An error occurred',
        status: error.response.status,
      };
      return Promise.reject(apiError);
    }
    
    return Promise.reject(error);
  }
);

/**
 * Health API Services
 */
export const healthApi = {
  /**
   * Get basic application health status (liveness probe)
   */
  async getLiveness(): Promise<HealthStatus> {
    const response = await apiClient.get<HealthStatus>('/healthz');
    return response.data;
  },

  /**
   * Get detailed health status of all components (readiness probe)
   */
  async getReadiness(): Promise<DetailedHealthResponse> {
    const response = await apiClient.get<DetailedHealthResponse>('/readyz');
    return response.data;
  },

  /**
   * Get health status for a specific component
   */
  async getComponentHealth(componentName: string): Promise<ComponentStatus> {
    const response = await apiClient.get<ComponentStatus>(
      `/health/components/${componentName}`
    );
    return response.data;
  },

  /**
   * Get AI models health status from readiness data
   */
  async getAIModelsHealth(): Promise<AIModelsComponentStatus> {
    const readinessResponse = await this.getReadiness();
    const aiModelsComponent = readinessResponse.components.find(c => c.name === 'ai_models');
    if (!aiModelsComponent) {
      throw new Error('AI models component not found in health data');
    }
    return aiModelsComponent as AIModelsComponentStatus;
  },
};

/**
 * Teams API Services
 */
export const teamsApi = {
  /**
   * Deploy a new AI team
   */
  async deployTeam(request: TeamDeploymentRequest): Promise<TeamResponse> {
    const response = await apiClient.post<TeamResponse>('/teams/deploy', request);
    return response.data;
  },

  /**
   * Get status of a specific team
   */
  async getTeamStatus(teamId: string): Promise<TeamStatus> {
    const response = await apiClient.get<TeamStatus>(`/teams/${teamId}/status`);
    return response.data;
  },

  /**
   * List all teams with optional filtering and pagination
   */
  async listTeams(params: TeamListParams = {}): Promise<TeamListResponse> {
    const response = await apiClient.get<TeamListResponse>('/teams', { params });
    return response.data;
  },

  /**
   * Delete a team
   */
  async deleteTeam(teamId: string): Promise<{ message: string; team_id: string; deleted_at: number }> {
    const response = await apiClient.delete(`/teams/${teamId}`);
    return response.data;
  },
};

/**
 * Tasks API Services
 */
export const tasksApi = {
  /**
   * Create a new task
   */
  async createTask(request: TaskCreateRequest): Promise<TaskCreateResponse> {
    const response = await apiClient.post<TaskCreateResponse>('/tasks', request);
    return response.data;
  },

  /**
   * Get detailed status of a specific task
   */
  async getTaskStatus(taskId: string): Promise<TaskStatusInfo> {
    const response = await apiClient.get<TaskStatusInfo>(`/tasks/${taskId}/status`);
    return response.data;
  },

  /**
   * Get the result of a completed task
   */
  async getTaskResult(taskId: string): Promise<TaskResult> {
    const response = await apiClient.get<TaskResult>(`/tasks/${taskId}/result`);
    return response.data;
  },

  /**
   * Cancel a running or pending task
   */
  async cancelTask(taskId: string): Promise<{ message: string; task_id: string; status: string; cancelled_at: number }> {
    const response = await apiClient.put(`/tasks/${taskId}/cancel`);
    return response.data;
  },

  /**
   * List tasks with filtering, sorting, and pagination
   */
  async listTasks(params: TaskListParams = {}): Promise<TaskListResponse> {
    const response = await apiClient.get<TaskListResponse>('/tasks', { params });
    return response.data;
  },
};

/**
 * Combined API client for convenience
 */
export const api = {
  health: healthApi,
  teams: teamsApi,
  tasks: tasksApi,
};

export default api;