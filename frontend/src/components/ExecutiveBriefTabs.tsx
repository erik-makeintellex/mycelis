/**
 * Executive Brief tab navigation component.
 *
 * Provides a tabbed interface for switching between different views in the
 * Executive Brief page: Deploy, Active Teams, Running Tasks, and Results.
 * Includes visual indicators (badges) showing counts for each tab when
 * relevant data is available.
 *
 * @param activeTab - Currently selected tab identifier
 * @param onTabChange - Callback function when tab selection changes
 * @param teamsCount - Number of active teams for badge display
 * @param runningTasksCount - Number of running tasks for badge display
 * @param completedTasksCount - Number of completed tasks for badge display
 * @returns {JSX.Element} Tab navigation with badges and hover effects
 */

import React from 'react';
import {
  UserGroupIcon,
  PlayIcon,
  EyeIcon,
  RocketLaunchIcon
} from '@heroicons/react/24/outline';

export type TabType = 'deploy' | 'active-teams' | 'running-tasks' | 'results';

interface ExecutiveBriefTabsProps {
  activeTab: TabType;
  onTabChange: (tab: TabType) => void;
  teamsCount?: number;
  runningTasksCount?: number;
  completedTasksCount?: number;
}

export const ExecutiveBriefTabs: React.FC<ExecutiveBriefTabsProps> = ({
  activeTab,
  onTabChange,
  teamsCount = 0,
  runningTasksCount = 0,
  completedTasksCount = 0
}) => {
  const tabs = [
    { id: 'deploy', name: 'Deploy', icon: RocketLaunchIcon },
    { id: 'active-teams', name: 'Active Teams', icon: UserGroupIcon },
    { id: 'running-tasks', name: 'Running Tasks', icon: PlayIcon },
    { id: 'results', name: 'Results', icon: EyeIcon },
  ];

  return (
    <div style={{ marginBottom: '2rem' }}>
      <nav style={{
        display: 'flex',
        gap: '0.25rem',
        padding: '0.25rem',
        borderRadius: '0.5rem',
        backgroundColor: '#0D1A2E'
      }}>
        {tabs.map((tab) => {
          const Icon = tab.icon;
          const isActive = activeTab === tab.id;

          return (
            <button
              key={tab.id}
              onClick={() => onTabChange(tab.id as TabType)}
              style={{
                display: 'flex',
                alignItems: 'center',
                gap: '0.5rem',
                padding: '0.75rem 1.25rem',
                borderRadius: '0.5rem',
                fontSize: '1.125rem',
                fontWeight: '500',
                border: 'none',
                cursor: 'pointer',
                transition: 'all 0.2s',
                backgroundColor: isActive ? '#1A3A69' : 'transparent',
                color: isActive ? 'white' : '#9CA3AF'
              }}
              onMouseOver={(e) => {
                if (!isActive) {
                  e.currentTarget.style.backgroundColor = 'rgba(75, 85, 99, 0.5)';
                  e.currentTarget.style.color = 'white';
                }
              }}
              onMouseOut={(e) => {
                if (!isActive) {
                  e.currentTarget.style.backgroundColor = 'transparent';
                  e.currentTarget.style.color = '#9CA3AF';
                }
              }}
            >
              <Icon className="w-4 h-4" style={{ width: '16px', height: '16px', minWidth: '16px', minHeight: '16px' }} />
              <span>{tab.name}</span>

              {/* Tab badges */}
              {tab.id === 'active-teams' && teamsCount > 0 && (
                <span style={{
                  backgroundColor: 'rgba(59, 130, 246, 0.2)',
                  color: '#60a5fa',
                  padding: '0.125rem 0.5rem',
                  borderRadius: '9999px',
                  fontSize: '0.875rem'
                }}>
                  {teamsCount}
                </span>
              )}
              {tab.id === 'running-tasks' && runningTasksCount > 0 && (
                <span style={{
                  backgroundColor: 'rgba(245, 158, 11, 0.2)',
                  color: '#fbbf24',
                  padding: '0.125rem 0.5rem',
                  borderRadius: '9999px',
                  fontSize: '0.875rem'
                }}>
                  {runningTasksCount}
                </span>
              )}
              {tab.id === 'results' && completedTasksCount > 0 && (
                <span style={{
                  backgroundColor: 'rgba(34, 197, 94, 0.2)',
                  color: '#4ade80',
                  padding: '0.125rem 0.5rem',
                  borderRadius: '9999px',
                  fontSize: '0.875rem'
                }}>
                  {completedTasksCount}
                </span>
              )}
            </button>
          );
        })}
      </nav>
    </div>
  );
};