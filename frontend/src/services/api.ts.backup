/**
 * Type-safe API client for Mycelis platform backend services.
 *
 * This service layer provides a comprehensive, typed interface to the Mycelis
 * backend API, supporting health monitoring, team deployment, and task management.
 * It includes automatic request correlation, error transformation, and detailed
 * logging for debugging and monitoring purposes.
 *
 * Key Features:
 * - Axios-based HTTP client with interceptors for logging and error handling
 * - Request correlation IDs for distributed tracing and debugging
 * - Type-safe interfaces matching backend API schemas
 * - Automatic error transformation to consistent ApiError format
 * - Support for health checks, team management, and task operations
 * - Environment-based configuration with development defaults
 *
 * The API client is organized into logical service groups (health, teams, tasks)
 * to support the Four Pillars architecture and enable reliable agent operations.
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
 * Health monitoring API services for system status and component health.
 *
 * Provides endpoints for checking overall system health, individual component
 * status, and specialized AI model availability. Used by the health dashboard
 * and system monitoring components to display real-time platform status.
 */
export const healthApi = {
  /**
   * Retrieve basic application liveness status.
   *
   * Performs a simple health check to verify the application is running
   * and responding to requests. Used for container orchestration liveness
   * probes and basic uptime monitoring.
   *
   * @returns {Promise<HealthStatus>} Basic health status with timestamp
   * @throws {ApiError} When the health endpoint is unreachable or returns error
   */
  async getLiveness(): Promise<HealthStatus> {
    const response = await apiClient.get<HealthStatus>('/healthz');
    return response.data;
  },

  /**
   * Retrieve comprehensive system readiness status for all components.
   *
   * Returns detailed health information for database, Redis, NATS, AI models,
   * and other critical system components. Used for readiness probes and
   * comprehensive health monitoring in the UI.
   *
   * @returns {Promise<DetailedHealthResponse>} Complete system status with component details
   * @throws {ApiError} When readiness check fails or components are unhealthy
   */
  async getReadiness(): Promise<DetailedHealthResponse> {
    const response = await apiClient.get<DetailedHealthResponse>('/readyz');
    return response.data;
  },

  /**
   * Retrieve health status for a specific system component.
   *
   * Queries individual component health to isolate issues and provide
   * targeted monitoring. Useful for debugging specific service failures
   * or monitoring critical dependencies.
   *
   * @param {string} componentName - Name of the component to check (e.g., 'database', 'redis')
   * @returns {Promise<ComponentStatus>} Individual component health status
   * @throws {ApiError} When component is not found or health check fails
   */
  async getComponentHealth(componentName: string): Promise<ComponentStatus> {
    const response = await apiClient.get<ComponentStatus>(
      `/health/components/${componentName}`
    );
    return response.data;
  },

  /**
   * Extract AI models health status from system readiness data.
   *
   * Filters the comprehensive readiness response to provide specific
   * information about AI model availability and configuration. Critical
   * for agent operation validation and troubleshooting AI connectivity.
   *
   * @returns {Promise<AIModelsComponentStatus>} AI models health and configuration
   * @throws {Error} When AI models component is not found in health data
   * @throws {ApiError} When readiness check fails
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
 * Team management API services for agent deployment and orchestration.
 *
 * Handles the deployment of AI agent teams, status monitoring, and lifecycle
 * management. Supports the Four Pillars architecture by enabling dynamic
 * agent orchestration and team composition for complex workflows.
 */
export const teamsApi = {
  /**
   * Deploy a new AI agent team for workflow execution.
   *
   * Creates and deploys a team of AI agents configured for a specific
   * workflow or task. Triggers the agent factory to instantiate agents
   * based on persona configuration and begin task execution.
   *
   * @param {TeamDeploymentRequest} request - Team configuration and deployment parameters
   * @returns {Promise<TeamResponse>} Team deployment confirmation with team ID and status
   * @throws {ApiError} When team deployment fails due to validation or resource constraints
   */
  async deployTeam(request: TeamDeploymentRequest): Promise<TeamResponse> {
    const response = await apiClient.post<TeamResponse>('/teams/deploy', request);
    return response.data;
  },

  /**
   * Retrieve current status of a deployed team.
   *
   * Queries the operational status of an active team, including agent
   * health, task progress, and resource utilization. Used for monitoring
   * team performance and detecting operational issues.
   *
   * @param {string} teamId - Unique identifier of the team to query
   * @returns {Promise<TeamStatus>} Current team status and agent information
   * @throws {ApiError} When team is not found or status check fails
   */
  async getTeamStatus(teamId: string): Promise<TeamStatus> {
    const response = await apiClient.get<TeamStatus>(`/teams/${teamId}/status`);
    return response.data;
  },

  /**
   * List all teams with filtering and pagination support.
   *
   * Retrieves a paginated list of teams with optional filtering by status,
   * creation date, or other criteria. Supports team management dashboard
   * and administrative operations.
   *
   * @param {TeamListParams} [params={}] - Optional filtering and pagination parameters
   * @returns {Promise<TeamListResponse>} Paginated list of teams with metadata
   * @throws {ApiError} When list operation fails or parameters are invalid
   */
  async listTeams(params: TeamListParams = {}): Promise<TeamListResponse> {
    const response = await apiClient.get<TeamListResponse>('/teams', { params });
    return response.data;
  },

  /**
   * Delete a team and clean up associated resources.
   *
   * Terminates all agents in the team, cleans up resources, and removes
   * the team from the system. This operation is irreversible and should
   * be used with caution.
   *
   * @param {string} teamId - Unique identifier of the team to delete
   * @returns {Promise<{message: string; team_id: string; deleted_at: number}>} Deletion confirmation
   * @throws {ApiError} When team deletion fails or team is not found
   */
  async deleteTeam(teamId: string): Promise<{ message: string; team_id: string; deleted_at: number }> {
    const response = await apiClient.delete(`/teams/${teamId}`);
    return response.data;
  },
};

/**
 * Task management API services for individual task operations and monitoring.
 *
 * Provides comprehensive task lifecycle management including creation,
 * status monitoring, result retrieval, and cancellation. Tasks are the
 * fundamental work units in the MCP (Model Context Protocol) system.
 */
export const tasksApi = {
  /**
   * Create a new task for agent execution.
   *
   * Initiates a new task in the system with specified parameters and
   * requirements. The task will be queued for agent assignment and
   * execution according to the Four Pillars architecture.
   *
   * @param {TaskCreateRequest} request - Task configuration and execution parameters
   * @returns {Promise<TaskCreateResponse>} Task creation confirmation with task ID
   * @throws {ApiError} When task creation fails due to validation or system constraints
   */
  async createTask(request: TaskCreateRequest): Promise<TaskCreateResponse> {
    const response = await apiClient.post<TaskCreateResponse>('/tasks', request);
    return response.data;
  },

  /**
   * Retrieve detailed execution status of a specific task.
   *
   * Provides comprehensive task status including current phase, progress
   * information, agent assignments, and execution metrics. Used for
   * real-time monitoring and progress tracking in the UI.
   *
   * @param {string} taskId - Unique identifier of the task to query
   * @returns {Promise<TaskStatusInfo>} Detailed task status and progress information
   * @throws {ApiError} When task is not found or status check fails
   */
  async getTaskStatus(taskId: string): Promise<TaskStatusInfo> {
    const response = await apiClient.get<TaskStatusInfo>(`/tasks/${taskId}/status`);
    return response.data;
  },

  /**
   * Retrieve the final result of a completed task.
   *
   * Returns the output, artifacts, and completion metadata for tasks
   * that have finished execution. Only available for tasks in completed
   * status with successful execution.
   *
   * @param {string} taskId - Unique identifier of the completed task
   * @returns {Promise<TaskResult>} Task output and completion metadata
   * @throws {ApiError} When task is not found, not completed, or result access fails
   */
  async getTaskResult(taskId: string): Promise<TaskResult> {
    const response = await apiClient.get<TaskResult>(`/tasks/${taskId}/result`);
    return response.data;
  },

  /**
   * Cancel a running or queued task.
   *
   * Terminates task execution and cleans up associated resources.
   * Running agents will be notified to stop gracefully. This operation
   * is irreversible once confirmed.
   *
   * @param {string} taskId - Unique identifier of the task to cancel
   * @returns {Promise<{message: string; task_id: string; status: string; cancelled_at: number}>} Cancellation confirmation
   * @throws {ApiError} When task cancellation fails or task is not found
   */
  async cancelTask(taskId: string): Promise<{ message: string; task_id: string; status: string; cancelled_at: number }> {
    const response = await apiClient.put(`/tasks/${taskId}/cancel`);
    return response.data;
  },

  /**
   * List tasks with comprehensive filtering and pagination support.
   *
   * Retrieves tasks with optional filtering by status, creation date,
   * team assignment, or other criteria. Supports sorting and pagination
   * for efficient task management dashboard operations.
   *
   * @param {TaskListParams} [params={}] - Optional filtering, sorting, and pagination parameters
   * @returns {Promise<TaskListResponse>} Paginated list of tasks with metadata
   * @throws {ApiError} When list operation fails or parameters are invalid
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