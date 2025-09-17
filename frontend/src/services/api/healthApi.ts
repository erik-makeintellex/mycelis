/**
 * Health monitoring API services for system status and component health.
 *
 * Provides endpoints for checking overall system health, individual component
 * status, and specialized AI model availability. Used by the health dashboard
 * and system monitoring components to display real-time platform status.
 */

import { apiClient } from './apiClient';
import type {
  HealthStatus,
  DetailedHealthResponse,
  ComponentStatus,
  AIModelsComponentStatus,
} from '../types';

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