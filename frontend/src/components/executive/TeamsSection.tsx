/**
 * Teams section component for displaying and managing deployed teams.
 *
 * Shows active executive briefing teams with their status, configuration,
 * and available actions. Provides team deployment navigation, task creation,
 * and team deletion capabilities with proper status indicators and loading states.
 *
 * @param teams - Array of deployed teams to display
 * @param onCreateTask - Callback when creating a task for a team
 * @param onDeleteTeam - Callback when deleting a team
 * @param onDeployNew - Callback to navigate to team deployment
 * @returns {JSX.Element} Teams management interface with cards and actions
 */

import React from 'react';
import { Users, Play, Trash2 } from 'lucide-react';
import type { TeamStatus } from '../../services/types';

interface TeamsSectionProps {
  teams: TeamStatus[];
  onCreateTask: (team: TeamStatus) => void;
  onDeleteTeam: (teamId: string) => void;
  onDeployNew: () => void;
}

export const TeamsSection: React.FC<TeamsSectionProps> = ({
  teams,
  onCreateTask,
  onDeleteTeam,
  onDeployNew
}) => {
  if (teams.length === 0) {
    return (
      <div className="space-y-4">
        <div className="flex items-center justify-between">
          <h2 className="text-xl font-semibold text-primary">Active Teams</h2>
          <button onClick={onDeployNew} className="btn btn-primary">
            <Users size={16} />
            Deploy New Team
          </button>
        </div>

        <div className="card text-center py-12">
          <Users className="w-12 h-12 text-secondary mx-auto mb-4" />
          <h3 className="text-lg font-semibold text-primary mb-2">No Teams Deployed</h3>
          <p className="text-secondary mb-4">
            Deploy your first Executive Briefing Team to get started.
          </p>
          <button onClick={onDeployNew} className="btn btn-primary">
            Deploy Team
          </button>
        </div>
      </div>
    );
  }

  return (
    <div className="space-y-4">
      <div className="flex items-center justify-between">
        <h2 className="text-xl font-semibold text-primary">Active Teams</h2>
        <button onClick={onDeployNew} className="btn btn-primary">
          <Users size={16} />
          Deploy New Team
        </button>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
        {teams.map((team) => (
          <div key={team.team_id} className="card">
            <div className="flex items-start justify-between mb-4">
              <div>
                <h3 className="font-semibold text-primary">{team.name}</h3>
                <p className="text-sm text-secondary">{team.description || 'No description provided'}</p>
              </div>
              <div className={`status-indicator ${
                team.status === 'ready' ? 'status-healthy' :
                team.status === 'deploying' ? 'status-warning' :
                'status-error'
              }`}>
                {team.status}
              </div>
            </div>

            <div className="space-y-2 text-sm text-secondary mb-4">
              <div className="flex justify-between">
                <span>Agents:</span>
                <span>{team.agents_count}</span>
              </div>
              <div className="flex justify-between">
                <span>AI Provider:</span>
                <span>{team.configuration.ai_provider}</span>
              </div>
              {team.current_task && (
                <div className="flex justify-between">
                  <span>Current Task:</span>
                  <span className="text-blue-electric">{team.current_task}</span>
                </div>
              )}
            </div>

            <div className="flex space-x-2">
              <button
                onClick={() => onCreateTask(team)}
                disabled={team.status !== 'ready'}
                className="btn btn-primary flex-1 disabled:opacity-50 disabled:cursor-not-allowed"
              >
                <Play size={16} />
                Create Task
              </button>
              <button
                onClick={() => onDeleteTeam(team.team_id)}
                className="btn btn-secondary text-red-400 hover:text-red-300"
              >
                <Trash2 size={16} />
              </button>
            </div>
          </div>
        ))}
      </div>
    </div>
  );
};