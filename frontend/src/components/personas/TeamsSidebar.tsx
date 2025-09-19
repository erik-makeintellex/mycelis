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
      style={{ width: '256px', minWidth: '256px', maxWidth: '256px', flexShrink: 0 }}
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

      {/* Teams List */}
      <div className="flex-1 overflow-y-auto p-3 space-y-1.5">
        {teams.map((team) => {
          const IconComponent = getTeamIcon(team.category);
          const isSelected = selectedTeams.includes(team.id);

          return (
            <div
              key={team.id}
              className={cn(
                "p-3 rounded-lg transition-all duration-300 group relative overflow-hidden border cursor-pointer",
                isSelected
                  ? "bg-gradient-to-r from-blue-electric/20 to-blue-electric/10 border-blue-electric/40 shadow-md shadow-blue-electric/10"
                  : "bg-grey-800/40 border-grey-700/50 hover:bg-grey-700/50 hover:border-grey-600/60"
              )}
              onClick={() => {
                console.log('Clicking team:', team.id);
                onToggleTeam(team.id);
              }}
            >
              {/* Background glow for selected */}
              {isSelected && (
                <div className="absolute inset-0 bg-gradient-to-r from-blue-electric/10 to-transparent opacity-50"></div>
              )}

              <div className="relative flex items-center space-x-2.5">
                {/* Checkbox */}
                <div className={cn(
                  "flex items-center justify-center w-3 h-3 rounded-sm border transition-all duration-300",
                  isSelected
                    ? "bg-blue-electric border-blue-electric"
                    : "border-grey-500 group-hover:border-grey-400"
                )}>
                  {isSelected && (
                    <svg className="w-1.5 h-1.5 text-navy-deep" fill="currentColor" viewBox="0 0 20 20">
                      <path fillRule="evenodd" d="M16.707 5.293a1 1 0 010 1.414l-8 8a1 1 0 01-1.414 0l-4-4a1 1 0 011.414-1.414L8 12.586l7.293-7.293a1 1 0 011.414 0z" clipRule="evenodd" />
                    </svg>
                  )}
                </div>

                {/* Team Icon */}
                <div className={cn(
                  "p-1.5 rounded-md transition-all duration-300",
                  isSelected
                    ? "bg-blue-electric/30 border border-blue-electric/40"
                    : "bg-grey-700/60 border border-grey-600/40 group-hover:bg-grey-600/70"
                )}>
                  <IconComponent className={cn(
                    "w-3.5 h-3.5 transition-colors duration-300",
                    isSelected ? "text-blue-electric" : "text-text-secondary group-hover:text-text-primary"
                  )} />
                </div>

                {/* Team Info */}
                <div className="flex-1 min-w-0">
                  <h3 className={cn(
                    "font-medium text-sm transition-colors duration-300 truncate",
                    isSelected ? "text-text-primary" : "text-text-secondary group-hover:text-text-primary"
                  )}>
                    {team.name}
                  </h3>
                  <p className={cn(
                    "text-xs transition-colors duration-300 mt-0.5",
                    isSelected ? "text-blue-electric/80" : "text-text-tertiary group-hover:text-text-secondary"
                  )}>
                    {team.agentCount} agent{team.agentCount !== 1 ? 's' : ''}
                  </p>
                </div>
              </div>
            </div>
          );
        })}
      </div>

      {/* Footer */}
      <div className="p-4 border-t border-grey-600/30">
        <div className="text-xs text-text-tertiary text-center">
          Team-based agent organization
        </div>
      </div>
    </div>
  );
};