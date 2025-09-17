/**
 * Task management API services for individual task operations and monitoring.
 *
 * Provides comprehensive task lifecycle management including creation,
 * status monitoring, result retrieval, and cancellation. Tasks are the
 * fundamental work units in the MCP (Model Context Protocol) system.
 */

import { apiClient } from './apiClient';
import type {
  TaskCreateRequest,
  TaskCreateResponse,
  TaskStatusInfo,
  TaskResult,
  TaskListResponse,
  TaskListParams,
} from '../types';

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