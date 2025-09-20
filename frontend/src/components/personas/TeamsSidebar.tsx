/**
 * TeamsSidebar - Vertical teams list with create team functionality
 * Replaces horizontal tabs with scalable team management interface
 */

import { useState } from 'react';
import { cn } from '../../utils/cn';
import { Button } from '../ui/Button';
import { Plus, Users, Search, FileText, BarChart3, Settings } from 'lucide-react';

interface Team {
  id: string;
  name: string;
  icon: string;
  agentCount: number;
  category: string;
}

interface TeamsSidebarProps {
  selectedTeams: string[];
  onToggleTeam: (teamId: string) => void;
}

const getTeamIcon = (category: string) => {
  switch (category) {
    case 'research':
      return Search;
    case 'content':
      return FileText;
    case 'analysis':
      return BarChart3;
    case 'orchestration':
      return Users;
    case 'custom':
      return Settings;
    default:
      return Users;
  }
};

export const TeamsSidebar = ({ selectedTeams, onToggleTeam }: TeamsSidebarProps) => {
  const [teams] = useState<Team[]>([
    { id: 'all', name: 'All Agents', icon: 'all', agentCount: 6, category: 'all' },
    { id: 'research-team', name: 'Research Team', icon: 'research', agentCount: 2, category: 'research' },
    { id: 'content-team', name: 'Content Team', icon: 'content', agentCount: 2, category: 'content' },
    { id: 'analysis-team', name: 'Analysis Team', icon: 'analysis', agentCount: 1, category: 'analysis' },
    { id: 'orchestration-team', name: 'Orchestration Team', icon: 'orchestration', agentCount: 1, category: 'orchestration' },
  ]);

  const handleCreateTeam = () => {
    // TODO: Implement create team modal
    console.log('Create new team');
  };

  return (
    <div
      className="w-64 min-w-64 max-w-64 bg-gradient-to-b from-navy-deep to-navy-medium border-r border-grey-600/30 flex flex-col h-full flex-shrink-0"
      style={{ width: '256px', minWidth: '256px', maxWidth: '256px', flexShrink: 0, height: '100%' }}
    >
      {/* Header */}
      <div className="p-4 border-b border-grey-600/30">
        <h2 className="text-lg font-bold text-text-primary mb-3 tracking-tight">Teams</h2>
        <Button
          onClick={handleCreateTeam}
          size="sm"
          className="w-full"
        >
          <Plus className="w-3 h-3 mr-2" />
          Create Team
        </Button>
      </div>

      {/* Teams List - Clean Checklist */}
      <div className="flex-1 overflow-y-auto" style={{ flex: '1 1 0%' }}>
        {teams.map((team) => {
          const isSelected = selectedTeams.includes(team.id);

          return (
            <div
              key={team.id}
              className={cn(
                "w-full h-16 flex items-center px-4 cursor-pointer transition-all duration-200 border-b border-white/20",
                isSelected
                  ? "bg-red-500 hover:bg-red-600"
                  : "bg-gray-700 hover:bg-gray-600"
              )}
              onClick={() => {
                console.log('Clicking team:', team.id);
                onToggleTeam(team.id);
              }}
            >
              {/* Checkbox */}
              <div className={cn(
                "flex items-center justify-center w-5 h-5 rounded border-2 transition-all duration-200 mr-4 flex-shrink-0",
                isSelected
                  ? "bg-blue-electric border-blue-electric"
                  : "border-grey-400 hover:border-grey-300"
              )}>
                {isSelected && (
                  <svg className="w-3 h-3 text-navy-deep" fill="currentColor" viewBox="0 0 20 20">
                    <path fillRule="evenodd" d="M16.707 5.293a1 1 0 010 1.414l-8 8a1 1 0 01-1.414 0l-4-4a1 1 0 011.414-1.414L8 12.586l7.293-7.293a1 1 0 011.414 0z" clipRule="evenodd" />
                  </svg>
                )}
              </div>

              {/* Team Name and Count */}
              <div className="flex-1 min-w-0">
                <div className="flex items-center justify-between">
                  <h3 className={cn(
                    "font-medium text-sm truncate transition-colors duration-200",
                    isSelected ? "text-white" : "text-text-secondary hover:text-text-primary"
                  )}>
                    {team.name}
                  </h3>
                  <span className={cn(
                    "text-xs ml-2 transition-colors duration-200 flex-shrink-0",
                    isSelected ? "text-blue-electric/90" : "text-text-tertiary"
                  )}>
                    {team.agentCount}
                  </span>
                </div>
              </div>
            </div>
          );
        })}
      </div>

      {/* Footer */}
      <div className="p-4 border-t border-grey-600/30 flex-shrink-0">
        <div className="text-xs text-text-tertiary text-center">
          Team-based agent organization
        </div>
      </div>
    </div>
  );
};