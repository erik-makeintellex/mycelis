/**
 * Team management API services for agent deployment and orchestration.
 *
 * Handles the deployment of AI agent teams, status monitoring, and lifecycle
 * management. Supports the Four Pillars architecture by enabling dynamic
 * agent orchestration and team composition for complex workflows.
 */

import { apiClient } from './apiClient';
import type {
  TeamDeploymentRequest,
  TeamResponse,
  TeamStatus,
  TeamListResponse,
  TeamListParams,
} from '../types';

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