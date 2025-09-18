/**
 * Running tasks tab component displaying active task execution.
 *
 * Provides real-time visibility into running tasks with progress indicators,
 * status badges, and detailed task information. Features responsive table
 * layout with visual progress bars and empty state handling for improved
 * user experience during task monitoring.
 *
 * @param runningTasks - Array of currently running tasks
 * @param isLoading - Loading state for tasks data
 * @param onDeployClick - Callback to switch to deploy tab
 * @returns {JSX.Element} Running tasks tab with progress visualization
 */

import React from 'react';
import { PlayIcon, RocketLaunchIcon } from '@heroicons/react/24/outline';

interface Task {
  task_id: string;
  title: string;
  description: string;
  status: string;
  progress_percentage: number;
  created_at: number;
}

interface RunningTasksTabProps {
  runningTasks: Task[];
  isLoading: boolean;
  onDeployClick: () => void;
}

export const RunningTasksTab: React.FC<RunningTasksTabProps> = ({
  runningTasks,
  isLoading,
  onDeployClick
}) => {
  if (isLoading) {
    return (
      <div style={{
        display: 'flex',
        alignItems: 'center',
        justifyContent: 'center',
        padding: '3rem 0'
      }}>
        <div style={{
          width: '2rem',
          height: '2rem',
          borderRadius: '50%',
          border: '2px solid transparent',
          borderTop: '2px solid #00BFFF',
          animation: 'spin 1s linear infinite'
        }}></div>
        <span style={{
          marginLeft: '0.75rem',
          color: '#8FA8CC',
          fontSize: '1.125rem'
        }}>
          Loading tasks...
        </span>
      </div>
    );
  }

  if (runningTasks.length === 0) {
    return (
      <div
        style={{
          backgroundColor: '#0D1A2E',
          borderRadius: '0.5rem',
          padding: '3rem',
          textAlign: 'center' as const,
          boxShadow: '0 10px 15px -3px rgba(0, 0, 0, 0.1), 0 4px 6px -2px rgba(0, 0, 0, 0.05)'
        }}
      >
        <PlayIcon className="w-12 h-12" style={{
          color: '#6b7280',
          margin: '0 auto 1rem',
          width: '48px',
          height: '48px',
          minWidth: '48px',
          minHeight: '48px'
        }} />
        <h3 style={{
          fontSize: '1.5rem',
          fontWeight: '600',
          color: 'white',
          marginBottom: '0.5rem'
        }}>
          No running tasks found.
        </h3>
        <p style={{
          color: '#9CA3AF',
          fontSize: '1.125rem',
          marginBottom: '1.5rem'
        }}>
          Deploy a team first, then create tasks to see them here.
        </p>
        <button
          onClick={onDeployClick}
          style={{
            display: 'inline-flex',
            alignItems: 'center',
            padding: '0.75rem 1.5rem',
            borderRadius: '0.5rem',
            fontSize: '1.125rem',
            fontWeight: '500',
            border: 'none',
            cursor: 'pointer',
            backgroundColor: '#00BFFF',
            color: '#0D1A2E',
            textDecoration: 'none'
          }}
        >
          <RocketLaunchIcon className="w-3.5 h-3.5 mr-2" style={{ width: '14px', height: '14px', minWidth: '14px', minHeight: '14px' }} />
          Deploy a New Team
        </button>
      </div>
    );
  }

  return (
    <div
      className="rounded-lg shadow-lg overflow-hidden"
      style={{ backgroundColor: '#0D1A2E' }}
    >
      <div className="overflow-x-auto">
        <table className="w-full">
          <thead style={{ backgroundColor: '#1A3A69' }}>
            <tr>
              <th className="px-6 py-3 text-left text-xs font-medium text-gray-300 uppercase tracking-wider">
                Task ID
              </th>
              <th className="px-6 py-3 text-left text-xs font-medium text-gray-300 uppercase tracking-wider">
                Title
              </th>
              <th className="px-6 py-3 text-left text-xs font-medium text-gray-300 uppercase tracking-wider">
                Status
              </th>
              <th className="px-6 py-3 text-left text-xs font-medium text-gray-300 uppercase tracking-wider">
                Progress
              </th>
              <th className="px-6 py-3 text-left text-xs font-medium text-gray-300 uppercase tracking-wider">
                Created At
              </th>
            </tr>
          </thead>
          <tbody className="divide-y divide-gray-700">
            {runningTasks.map((task) => (
              <tr key={task.task_id} className="hover:bg-gray-800/50">
                <td className="px-6 py-4 whitespace-nowrap text-sm font-mono text-gray-400">
                  {task.task_id.split('-')[0]}...
                </td>
                <td className="px-6 py-4">
                  <div>
                    <div className="text-sm font-medium text-white">{task.title}</div>
                    <div className="text-sm text-gray-400">{task.description}</div>
                  </div>
                </td>
                <td className="px-6 py-4 whitespace-nowrap">
                  <span className="inline-flex px-2 py-1 text-xs font-semibold rounded-full bg-yellow-500/20 text-yellow-400">
                    {task.status}
                  </span>
                </td>
                <td className="px-6 py-4 whitespace-nowrap">
                  <div className="w-full bg-gray-700 rounded-full h-2">
                    <div
                      className="bg-blue-400 h-2 rounded-full transition-all"
                      style={{ width: `${task.progress_percentage}%` }}
                    ></div>
                  </div>
                  <span className="text-xs text-gray-400 mt-1">{task.progress_percentage}%</span>
                </td>
                <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-400">
                  {new Date(task.created_at * 1000).toLocaleDateString()}
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  );
};