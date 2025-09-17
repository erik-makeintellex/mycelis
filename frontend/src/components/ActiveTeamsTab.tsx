/**
 * Active Teams tab content for Executive Brief.
 *
 * Displays a table of active teams with status indicators and metadata.
 * Includes loading states, empty states, and proper data visualization
 * following MakeIntellex design system patterns.
 *
 * @param teams - Array of active teams to display
 * @param isLoading - Loading state for teams data
 * @param onDeployClick - Callback to switch to deploy tab
 * @returns {JSX.Element} Teams table with loading and empty states
 */

import React from 'react';
import { UserGroupIcon } from '@heroicons/react/24/outline';
import { LoadingSpinner } from './LoadingSpinner';
import { EmptyState } from './EmptyState';
import { TeamsTable } from './TeamsTable';

interface Team {
  team_id: string;
  name: string;
  team_type: string;
  status: string;
  agents_count: number;
  created_at: number;
}

interface ActiveTeamsTabProps {
  teams: Team[];
  isLoading: boolean;
  onDeployClick: () => void;
}

export const ActiveTeamsTab: React.FC<ActiveTeamsTabProps> = ({
  teams,
  isLoading,
  onDeployClick
}) => {
  if (isLoading) {
    return <LoadingSpinner text="Loading teams..." />;
  }

  if (teams.length === 0) {
    return (
      <EmptyState
        icon={UserGroupIcon}
        title="No active teams found."
        description="Deploy your first Executive Briefing Team to get started."
        onAction={onDeployClick}
      />
    );
  }

  return <TeamsTable teams={teams} />;
};