/**
 * TeamsSidebar - Simple checkbox interface for team type filtering
 * Basic checkboxes to control which team types are shown
 */

import { cn } from '../../utils/cn';

interface TeamType {
  id: string;
  name: string;
  category: string;
}

interface TeamsSidebarProps {
  selectedTeams: string[];
  onToggleTeam: (teamId: string) => void;
}

export const TeamsSidebar = ({ selectedTeams, onToggleTeam }: TeamsSidebarProps) => {
  const teamTypes: TeamType[] = [
    { id: 'all', name: 'All Agents', category: 'all' },
    { id: 'research', name: 'Research', category: 'research' },
    { id: 'content', name: 'Content', category: 'content' },
    { id: 'analysis', name: 'Analysis', category: 'analysis' },
    { id: 'orchestration', name: 'Orchestration', category: 'orchestration' },
    { id: 'custom', name: 'Custom', category: 'custom' },
  ];

  return (
    <div
      className="w-64 min-w-64 max-w-64 bg-gradient-to-b from-navy-deep to-navy-medium border-r border-grey-600/30 flex flex-col h-full flex-shrink-0"
      style={{ width: '256px', minWidth: '256px', maxWidth: '256px', flexShrink: 0, height: '100%' }}
    >
      {/* Header */}
      <div className="p-4 border-b border-grey-600/30">
        <h2 className="text-lg font-bold text-text-primary tracking-tight">Teams</h2>
      </div>

      {/* Simple Checkbox List */}
      <div className="flex-1 p-4">
        {teamTypes.map((teamType) => {
          const isChecked = selectedTeams.includes(teamType.id);

          return (
            <div
              key={teamType.id}
              className="flex items-center mb-3 cursor-pointer"
              onClick={() => onToggleTeam(teamType.id)}
            >
              {/* Simple Checkbox */}
              <div className={cn(
                "flex items-center justify-center w-4 h-4 rounded border-2 transition-all duration-200 mr-3 flex-shrink-0",
                isChecked
                  ? "bg-blue-electric border-blue-electric"
                  : "border-grey-400 hover:border-grey-300"
              )}>
                {isChecked && (
                  <svg className="w-3 h-3 text-navy-deep" fill="currentColor" viewBox="0 0 20 20">
                    <path fillRule="evenodd" d="M16.707 5.293a1 1 0 010 1.414l-8 8a1 1 0 01-1.414 0l-4-4a1 1 0 011.414-1.414L8 12.586l7.293-7.293a1 1 0 011.414 0z" clipRule="evenodd" />
                  </svg>
                )}
              </div>

              {/* Team Name */}
              <span className={cn(
                "text-sm transition-colors duration-200 select-none",
                isChecked ? "text-white font-medium" : "text-text-secondary hover:text-text-primary"
              )}>
                {teamType.name}
              </span>
            </div>
          );
        })}
      </div>
    </div>
  );
};