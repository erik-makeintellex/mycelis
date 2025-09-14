/**
 * React Query hooks for Mycelis platform API with caching and state management.
 *
 * Provides a comprehensive set of React hooks that integrate the platform API
 * services with React Query for efficient data fetching, caching, and
 * synchronization. Includes optimistic updates, automatic refetching,
 * and intelligent cache invalidation strategies.
 *
 * Key Features:
 * - Type-safe hooks for all health, teams, and tasks API endpoints
 * - Intelligent caching strategies with configurable stale times and refetch intervals
 * - Optimistic updates for mutations to improve user experience
 * - Automatic cache invalidation and data synchronization
 * - Error handling and loading states built into each hook
 * - Support for polling and real-time data updates
 *
 * The hooks are organized by service domain (health, teams, tasks) and include
 * both query hooks for data fetching and mutation hooks for data modification.
 * This enables reactive UI updates and efficient state management across the
 * application supporting the Four Pillars architecture requirements.
 */

import {
  useQuery,
  useMutation,
  useQueryClient, 
  UseQueryOptions, 
  UseMutationOptions 
} from '@tanstack/react-query';
import { api } from '../services/api';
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
} from '../services/types';

// Query Keys for consistent caching
export const QUERY_KEYS = {
  health: {
    liveness: ['health', 'liveness'] as const,
    readiness: ['health', 'readiness'] as const,
    component: (name: string) => ['health', 'component', name] as const,
    aiModels: ['health', 'ai-models'] as const,
  },
  teams: {
    all: ['teams'] as const,
    list: (params: TeamListParams) => ['teams', 'list', params] as const,
    detail: (id: string) => ['teams', 'detail', id] as const,
  },
  tasks: {
    all: ['tasks'] as const,
    list: (params: TaskListParams) => ['tasks', 'list', params] as const,
    detail: (id: string) => ['tasks', 'detail', id] as const,
    result: (id: string) => ['tasks', 'result', id] as const,
  },
} as const;

/**
 * Health API Hooks
 */
export const useHealthLiveness = (
  options?: UseQueryOptions<HealthStatus, ApiError>
) => {
  return useQuery({
    queryKey: QUERY_KEYS.health.liveness,
    queryFn: api.health.getLiveness,
    refetchInterval: 30000, // Refetch every 30 seconds
    staleTime: 10000, // Data is fresh for 10 seconds
    ...options,
  });
};

export const useHealthReadiness = (
  options?: UseQueryOptions<DetailedHealthResponse, ApiError>
) => {
  return useQuery({
    queryKey: QUERY_KEYS.health.readiness,
    queryFn: api.health.getReadiness,
    refetchInterval: 30000,
    staleTime: 10000,
    ...options,
  });
};

export const useComponentHealth = (
  componentName: string,
  options?: UseQueryOptions<ComponentStatus, ApiError>
) => {
  return useQuery({
    queryKey: QUERY_KEYS.health.component(componentName),
    queryFn: () => api.health.getComponentHealth(componentName),
    enabled: !!componentName,
    refetchInterval: 30000,
    staleTime: 10000,
    ...options,
  });
};

export const useAIModelsHealth = (
  options?: UseQueryOptions<AIModelsComponentStatus, ApiError>
) => {
  return useQuery({
    queryKey: QUERY_KEYS.health.aiModels,
    queryFn: api.health.getAIModelsHealth,
    refetchInterval: 30000,
    staleTime: 10000,
    ...options,
  });
};

/**
 * System Status Hook - Simplified to use readiness endpoint
 */
export const useSystemStatus = () => {
  const { data: readiness, isLoading, isError } = useHealthReadiness();

  const components = readiness?.components || [];
  const isHealthy = readiness?.status === 'healthy' &&
                   components.every((c: any) => c.status === 'healthy');

  return {
    isLoading,
    isError,
    isHealthy,
    components,
    readiness
  };
};

/**
 * Teams API Hooks
 */
export const useTeamsList = (
  params: TeamListParams = {},
  options?: UseQueryOptions<TeamListResponse, ApiError>
) => {
  return useQuery({
    queryKey: QUERY_KEYS.teams.list(params),
    queryFn: () => api.teams.listTeams(params),
    staleTime: 5000,
    ...options,
  });
};

export const useTeamStatus = (
  teamId: string,
  options?: UseQueryOptions<TeamStatus, ApiError>
) => {
  return useQuery({
    queryKey: QUERY_KEYS.teams.detail(teamId),
    queryFn: () => api.teams.getTeamStatus(teamId),
    enabled: !!teamId,
    refetchInterval: 30000, // 30 seconds
    staleTime: 2000,
    ...options,
  });
};

export const useDeployTeam = (
  options?: UseMutationOptions<TeamResponse, ApiError, TeamDeploymentRequest>
) => {
  const queryClient = useQueryClient();

  return useMutation({
    mutationFn: api.teams.deployTeam,
    onSuccess: (data) => {
      // Invalidate teams list to show the new team
      queryClient.invalidateQueries({ queryKey: QUERY_KEYS.teams.all });
      
      // Optimistically add the new team to the cache if team_id is available
      if (data.team_id) {
        queryClient.setQueryData(
          QUERY_KEYS.teams.detail(data.team_id),
          {
            team_id: data.team_id,
            status: data.status,
            created_at: data.created_at,
          }
        );
      }
    },
    ...options,
  });
};

export const useDeleteTeam = (
  options?: UseMutationOptions<any, ApiError, string>
) => {
  const queryClient = useQueryClient();

  return useMutation({
    mutationFn: api.teams.deleteTeam,
    onSuccess: (_, teamId) => {
      // Remove team from cache
      queryClient.removeQueries({ queryKey: QUERY_KEYS.teams.detail(teamId) });
      
      // Invalidate teams list
      queryClient.invalidateQueries({ queryKey: QUERY_KEYS.teams.all });
    },
    ...options,
  });
};

/**
 * Tasks API Hooks
 */
export const useTasksList = (
  params: TaskListParams = {},
  options?: UseQueryOptions<TaskListResponse, ApiError>
) => {
  return useQuery({
    queryKey: QUERY_KEYS.tasks.list(params),
    queryFn: () => api.tasks.listTasks(params),
    staleTime: 5000,
    ...options,
  });
};

export const useTaskStatus = (
  taskId: string,
  options?: UseQueryOptions<TaskStatusInfo, ApiError>
) => {
  return useQuery({
    queryKey: QUERY_KEYS.tasks.detail(taskId),
    queryFn: () => api.tasks.getTaskStatus(taskId),
    enabled: !!taskId,
    refetchInterval: 5000, // 5 seconds for active monitoring
    staleTime: 1000,
    ...options,
  });
};

export const useTaskResult = (
  taskId: string,
  options?: UseQueryOptions<TaskResult, ApiError>
) => {
  return useQuery({
    queryKey: QUERY_KEYS.tasks.result(taskId),
    queryFn: () => api.tasks.getTaskResult(taskId),
    enabled: !!taskId,
    staleTime: Infinity, // Results don't change once available
    ...options,
  });
};

export const useCreateTask = (
  options?: UseMutationOptions<TaskCreateResponse, ApiError, TaskCreateRequest>
) => {
  const queryClient = useQueryClient();

  return useMutation({
    mutationFn: api.tasks.createTask,
    onSuccess: (data) => {
      // Invalidate tasks list to show the new task
      queryClient.invalidateQueries({ queryKey: QUERY_KEYS.tasks.all });
      
      // Optimistically add the new task to the cache
      queryClient.setQueryData(
        QUERY_KEYS.tasks.detail(data.task_id),
        {
          task_id: data.task_id,
          status: data.status,
          created_at: data.created_at,
        }
      );
    },
    ...options,
  });
};

export const useCancelTask = (
  options?: UseMutationOptions<any, ApiError, string>
) => {
  const queryClient = useQueryClient();

  return useMutation({
    mutationFn: api.tasks.cancelTask,
    onSuccess: (_, taskId) => {
      // Invalidate task status to refetch updated status
      queryClient.invalidateQueries({ queryKey: QUERY_KEYS.tasks.detail(taskId) });
      
      // Invalidate tasks list
      queryClient.invalidateQueries({ queryKey: QUERY_KEYS.tasks.all });
    },
    ...options,
  });
};

