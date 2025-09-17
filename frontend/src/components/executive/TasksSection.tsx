/**
 * Tasks section component for displaying and managing executive brief tasks.
 *
 * Shows task creation form when a team is selected, displays all tasks with
 * their status and progress, and provides task management actions including
 * cancellation and result viewing. Handles task lifecycle and status updates.
 *
 * @param tasks - Array of tasks to display
 * @param selectedTeam - Currently selected team for task creation
 * @param onCreateTask - Callback when creating a new task
 * @param onCancelTask - Callback when canceling a running task
 * @param onViewResults - Callback when viewing task results
 * @param isCreatingTask - Whether task creation is in progress
 * @returns {JSX.Element} Tasks management interface with creation and listing
 */

import React from 'react';
import { FileText, Eye, Square } from 'lucide-react';
import { TaskCreationForm } from '../TaskCreationForm';
import type { TeamStatus, TaskStatusInfo } from '../../services/types';

interface TasksSectionProps {
  tasks: TaskStatusInfo[];
  selectedTeam: TeamStatus | null;
  onCreateTask: (data: any) => Promise<void>;
  onCancelTask: (taskId: string) => void;
  onViewResults: (task: TaskStatusInfo) => void;
  isCreatingTask: boolean;
}

export const TasksSection: React.FC<TasksSectionProps> = ({
  tasks,
  selectedTeam,
  onCreateTask,
  onCancelTask,
  onViewResults,
  isCreatingTask
}) => {
  return (
    <div className="space-y-4">
      <div className="flex items-center justify-between">
        <h2 className="text-xl font-semibold text-primary">Executive Brief Tasks</h2>
        {selectedTeam && (
          <div className="text-sm text-secondary">
            Assigned to: <span className="text-primary">{selectedTeam.name}</span>
          </div>
        )}
      </div>

      {selectedTeam && (
        <div className="card mb-6">
          <h3 className="text-lg font-semibold text-primary mb-4">Create New Task</h3>
          <TaskCreationForm
            onSubmit={onCreateTask}
            isLoading={isCreatingTask}
          />
        </div>
      )}

      {tasks.length === 0 ? (
        <div className="card text-center py-12">
          <FileText className="w-12 h-12 text-secondary mx-auto mb-4" />
          <h3 className="text-lg font-semibold text-primary mb-2">No Tasks Created</h3>
          <p className="text-secondary mb-4">
            {selectedTeam
              ? 'Create your first executive brief task.'
              : 'Select a team first, then create tasks.'
            }
          </p>
        </div>
      ) : (
        <div className="space-y-4">
          {tasks.map((task) => (
            <div key={task.task_id} className="card">
              <div className="flex items-start justify-between mb-4">
                <div className="flex-1">
                  <h3 className="font-semibold text-primary">{task.title}</h3>
                  <p className="text-sm text-secondary mb-2">{task.description}</p>

                  {task.current_step && (
                    <p className="text-sm text-blue-electric mb-2">
                      Current step: {task.current_step}
                    </p>
                  )}

                  {task.progress_percentage > 0 && (
                    <div className="mb-2">
                      <div className="flex justify-between text-sm text-secondary mb-1">
                        <span>Progress</span>
                        <span>{task.progress_percentage}%</span>
                      </div>
                      <div className="bg-navy-deep rounded-full h-2">
                        <div
                          className="bg-blue-electric h-2 rounded-full transition-all"
                          style={{ width: `${task.progress_percentage}%` }}
                        />
                      </div>
                    </div>
                  )}
                </div>

                <div className="flex items-center space-x-2 ml-4">
                  <div className={`status-indicator ${
                    task.status === 'completed' ? 'status-healthy' :
                    task.status === 'running' ? 'status-warning' :
                    task.status === 'failed' ? 'status-error' :
                    'text-secondary'
                  }`}>
                    {task.status}
                  </div>

                  {task.status === 'running' && (
                    <button
                      onClick={() => onCancelTask(task.task_id)}
                      className="btn btn-secondary text-red-400 hover:text-red-300 text-xs px-2 py-1"
                    >
                      <Square size={12} />
                    </button>
                  )}

                  {task.status === 'completed' && (
                    <button
                      onClick={() => onViewResults(task)}
                      className="btn btn-primary text-xs px-2 py-1"
                    >
                      <Eye size={12} />
                    </button>
                  )}
                </div>
              </div>

              <div className="flex justify-between text-xs text-secondary">
                <span>Priority: {task.priority}</span>
                <span>Created: {new Date(task.created_at * 1000).toLocaleDateString()}</span>
              </div>
            </div>
          ))}
        </div>
      )}
    </div>
  );
};