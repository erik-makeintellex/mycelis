/**
 * Reusable tasks table component.
 *
 * Displays task data in a table format with different styling for running
 * vs completed tasks. Includes progress indicators and action buttons.
 *
 * @param tasks - Array of task objects to display
 * @param isRunning - Whether these are running tasks (affects styling)
 * @param onViewResult - Callback for viewing task results (completed tasks only)
 * @returns {JSX.Element} Tasks table with appropriate columns and styling
 */

import React from 'react';

interface Task {
  task_id: string;
  title: string;
  description: string;
  status: string;
  progress_percentage?: number;
  created_at: number;
  completed_at?: number;
}

interface TasksTableProps {
  tasks: Task[];
  isRunning: boolean;
  onViewResult?: (taskId: string) => void;
}

export const TasksTable: React.FC<TasksTableProps> = ({
  tasks,
  isRunning,
  onViewResult
}) => {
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
                {isRunning ? 'Progress' : 'Completed At'}
              </th>
              <th className="px-6 py-3 text-left text-xs font-medium text-gray-300 uppercase tracking-wider">
                {isRunning ? 'Created At' : 'Actions'}
              </th>
            </tr>
          </thead>
          <tbody className="divide-y divide-gray-700">
            {tasks.map((task) => (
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
                  <span className={`inline-flex px-2 py-1 text-xs font-semibold rounded-full ${
                    isRunning
                      ? 'bg-yellow-500/20 text-yellow-400'
                      : 'bg-green-500/20 text-green-400'
                  }`}>
                    {task.status}
                  </span>
                </td>
                <td className="px-6 py-4 whitespace-nowrap">
                  {isRunning ? (
                    <div>
                      <div className="w-full bg-gray-700 rounded-full h-2">
                        <div
                          className="bg-blue-400 h-2 rounded-full transition-all"
                          style={{ width: `${task.progress_percentage || 0}%` }}
                        ></div>
                      </div>
                      <span className="text-xs text-gray-400 mt-1">
                        {task.progress_percentage || 0}%
                      </span>
                    </div>
                  ) : (
                    <span className="text-sm text-gray-400">
                      {task.completed_at
                        ? new Date(task.completed_at * 1000).toLocaleDateString()
                        : 'N/A'
                      }
                    </span>
                  )}
                </td>
                <td className="px-6 py-4 whitespace-nowrap text-sm">
                  {isRunning ? (
                    <span className="text-gray-400">
                      {new Date(task.created_at * 1000).toLocaleDateString()}
                    </span>
                  ) : (
                    <button
                      className="text-blue-400 hover:text-blue-300 font-medium"
                      onClick={() => onViewResult?.(task.task_id)}
                    >
                      View Result
                    </button>
                  )}
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  );
};