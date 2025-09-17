/**
 * Tasks tab content for Executive Brief (Running Tasks and Results).
 *
 * Provides a reusable component for displaying both running tasks and completed
 * tasks with different visual styling. Includes progress indicators for running
 * tasks and action buttons for completed tasks.
 *
 * @param tasks - Array of tasks to display
 * @param isLoading - Loading state for tasks data
 * @param tabType - Type of tab ('running' or 'results')
 * @param onDeployClick - Callback to switch to deploy tab
 * @param onViewResult - Callback for viewing task results (results tab only)
 * @returns {JSX.Element} Tasks table with appropriate styling and actions
 */

import React from 'react';
import { PlayIcon, DocumentTextIcon } from '@heroicons/react/24/outline';
import { LoadingSpinner } from './LoadingSpinner';
import { EmptyState } from './EmptyState';
import { TasksTable } from './TasksTable';

interface Task {
  task_id: string;
  title: string;
  description: string;
  status: string;
  progress_percentage?: number;
  created_at: number;
  completed_at?: number;
}

interface TasksTabProps {
  tasks: Task[];
  isLoading: boolean;
  tabType: 'running' | 'results';
  onDeployClick: () => void;
  onViewResult?: (taskId: string) => void;
}

export const TasksTab: React.FC<TasksTabProps> = ({
  tasks,
  isLoading,
  tabType,
  onDeployClick,
  onViewResult
}) => {
  const isRunning = tabType === 'running';
  const Icon = isRunning ? PlayIcon : DocumentTextIcon;
  const emptyTitle = isRunning ? 'No running tasks found.' : 'No completed results found.';
  const emptyDescription = isRunning
    ? 'Deploy a team first, then create tasks to see them here.'
    : 'Complete some tasks to see results here.';
  const loadingText = isRunning ? 'Loading tasks...' : 'Loading results...';

  if (isLoading) {
    return <LoadingSpinner text={loadingText} />;
  }

  if (tasks.length === 0) {
    return (
      <EmptyState
        icon={Icon}
        title={emptyTitle}
        description={emptyDescription}
        onAction={onDeployClick}
      />
    );
  }

  return (
    <TasksTable
      tasks={tasks}
      isRunning={isRunning}
      onViewResult={onViewResult}
    />
  );
};