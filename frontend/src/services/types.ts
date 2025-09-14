/**
 * Comprehensive type definitions for Mycelis platform API interfaces.
 *
 * Provides TypeScript type definitions for all API requests, responses,
 * and data structures used throughout the platform. These types ensure
 * type safety across the frontend application and provide clear contracts
 * for API communication with the backend services.
 *
 * Key Features:
 * - Complete coverage of health monitoring, team management, and task operations
 * - Type-safe request and response structures for all API endpoints
 * - Support for pagination, filtering, and sorting parameters
 * - Error handling types for consistent error management
 * - Status enums and union types for controlled state values
 * - Metadata and configuration types for flexible agent orchestration
 *
 * These types align with the backend API schemas and support the Four Pillars
 * architecture by providing clear interfaces for MCP document handling,
 * agent persona management, tool definitions, and workflow orchestration.
 */

// Health Types
export interface HealthStatus {
  status: 'healthy' | 'degraded' | 'unhealthy';
  timestamp: number;
  service: string;
  version: string;
  environment: string;
}

export interface ComponentStatus {
  name: string;
  status: 'healthy' | 'degraded' | 'unhealthy' | 'unavailable';
  response_time_ms: number;
  details: Record<string, any>;
  error: string;
}

export interface AIModelsHealthDetails {
  ai_mode: 'local' | 'cloud' | 'hybrid';
  air_gapped: boolean;
  models_available: string[];
  models_unavailable: string[];
  ollama_status: 'healthy' | 'unhealthy' | 'unavailable';
  localai_status: 'healthy' | 'unhealthy' | 'unavailable';
}

export interface AIModelsComponentStatus extends ComponentStatus {
  details: AIModelsHealthDetails;
}

export interface DetailedHealthResponse {
  status: string;
  timestamp: number;
  service: string;
  version: string;
  environment: string;
  uptime_seconds: number;
  components: ComponentStatus[];
  summary: Record<string, number>;
}

// Team Types
export interface TeamDeploymentRequest {
  // Task information
  task_title: string;
  task_description?: string;
  task_type: string;
  
  // Team configuration
  team_name: string;
  team_type: string;
  ai_provider: string;
  model_name?: string;
  
  // Agent configuration
  agents?: Array<Record<string, any>>;
  
  // Additional parameters
  parameters?: Record<string, any>;
}

export interface TeamResponse {
  task_id: string;
  team_id?: string;
  message: string;
  status: string;
  created_at: string;
  websocket_url: string;
}

export interface TeamStatus {
  team_id: string;
  name: string;
  team_type: string;
  status: string;
  created_at: number;
  updated_at: number;
  agents_count: number;
  configuration: Record<string, any>;
  current_task?: string;
  error_message?: string;
  description?: string;
}

export interface TeamListResponse {
  teams: TeamStatus[];
  total: number;
  page: number;
  page_size: number;
}

// Task Types
export type TaskStatus = 'pending' | 'running' | 'completed' | 'failed' | 'cancelled';
export type TaskPriority = 'low' | 'medium' | 'high' | 'urgent';

export interface TaskCreateRequest {
  title: string;
  description: string;
  task_type: string;
  team_id?: string;
  priority: TaskPriority;
  parameters: Record<string, any>;
  deadline?: number;
  metadata: Record<string, any>;
}

export interface TaskCreateResponse {
  task_id: string;
  message: string;
  status: TaskStatus;
  created_at: number;
  estimated_completion?: number;
}

export interface TaskResult {
  result_type: string;
  content: Record<string, any>;
  artifacts: string[];
  metrics: Record<string, number>;
  created_at: number;
}

export interface TaskStatusInfo {
  task_id: string;
  title: string;
  description: string;
  task_type: string;
  status: TaskStatus;
  priority: TaskPriority;
  team_id?: string;
  assigned_team_name?: string;
  created_at: number;
  updated_at: number;
  started_at?: number;
  completed_at?: number;
  progress_percentage: number;
  current_step?: string;
  parameters: Record<string, any>;
  metadata: Record<string, any>;
  error_message?: string;
  result?: TaskResult;
}

export interface TaskListResponse {
  tasks: TaskStatusInfo[];
  total: number;
  page: number;
  page_size: number;
  filters_applied: Record<string, any>;
}

// API Response wrapper
export interface ApiResponse<T> {
  data: T;
  status: number;
  message?: string;
}

// Error types
export interface ApiError {
  detail: string | Array<{
    loc: (string | number)[];
    msg: string;
    type: string;
  }>;
  status: number;
}

// Query parameters
export interface PaginationParams {
  page?: number;
  page_size?: number;
}

export interface TeamListParams extends PaginationParams {
  status_filter?: string;
  team_type_filter?: string;
}

export interface TaskListParams extends PaginationParams {
  status_filter?: TaskStatus;
  priority_filter?: TaskPriority;
  task_type_filter?: string;
  team_id_filter?: string;
  sort_by?: string;
  sort_order?: 'asc' | 'desc';
}