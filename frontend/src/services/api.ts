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

import { healthApi } from './api/healthApi';
import { teamsApi } from './api/teamsApi';
import { tasksApi } from './api/tasksApi';
import { externalProvidersApi } from './api/externalProvidersApi';

// Re-export the individual API modules
export { healthApi } from './api/healthApi';
export { teamsApi } from './api/teamsApi';
export { tasksApi } from './api/tasksApi';
export { externalProvidersApi } from './api/externalProvidersApi';
export { apiClient } from './api/apiClient';

/**
 * Combined API client for convenience
 */
export const api = {
  health: healthApi,
  teams: teamsApi,
  tasks: tasksApi,
  externalProviders: externalProvidersApi,
};

export default api;