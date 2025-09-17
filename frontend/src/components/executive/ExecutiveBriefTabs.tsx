/**
 * Tab navigation component for Executive Brief workflow sections.
 *
 * Provides navigation between different workflow sections including team
 * deployment, team management, task management, and results viewing.
 * Displays count badges for teams, tasks, and completed results.
 *
 * @param activeTab - Currently active tab identifier
 * @param onTabChange - Callback when tab selection changes
 * @param teamsCount - Number of deployed teams
 * @param tasksCount - Number of created tasks
 * @param resultsCount - Number of completed tasks with results
 * @returns {JSX.Element} Tab navigation with counts and active indicators
 */

import React from 'react';
import { FileText, Users, Eye } from 'lucide-react';

interface ExecutiveBriefTabsProps {
  activeTab: 'deploy' | 'teams' | 'tasks' | 'results';
  onTabChange: (tab: 'deploy' | 'teams' | 'tasks' | 'results') => void;
  teamsCount?: number;
  tasksCount?: number;
  resultsCount?: number;
}

export const ExecutiveBriefTabs: React.FC<ExecutiveBriefTabsProps> = ({
  activeTab,
  onTabChange,
  teamsCount,
  tasksCount,
  resultsCount
}) => {
  const tabs = [
    { id: 'deploy' as const, name: 'Deploy Team', icon: Users, count: undefined, isResults: false },
    { id: 'teams' as const, name: 'Teams', icon: Users, count: teamsCount, isResults: false },
    { id: 'tasks' as const, name: 'Tasks', icon: FileText, count: tasksCount, isResults: false },
    { id: 'results' as const, name: 'Results', icon: Eye, count: resultsCount, isResults: true },
  ];

  return (
    <div className="flex justify-center">
      <nav className="flex space-x-1 bg-navy-deep/50 p-1 rounded-lg">
        {tabs.map((tab) => {
          const Icon = tab.icon;
          return (
            <button
              key={tab.id}
              onClick={() => onTabChange(tab.id)}
              className={`flex items-center space-x-2 px-4 py-2 rounded-md text-sm font-medium transition-colors ${
                activeTab === tab.id
                  ? 'bg-blue-electric text-navy-deep'
                  : 'text-secondary hover:text-primary'
              }`}
            >
              <Icon size={16} />
              <span>{tab.name}</span>
              {tab.count && tab.count > 0 && (
                <span className={`px-2 py-0.5 rounded-full text-xs ${
                  tab.isResults
                    ? 'bg-green-400/20 text-green-400'
                    : 'bg-blue-electric/20 text-blue-electric'
                }`}>
                  {tab.count}
                </span>
              )}
            </button>
          );
        })}
      </nav>
    </div>
  );
};