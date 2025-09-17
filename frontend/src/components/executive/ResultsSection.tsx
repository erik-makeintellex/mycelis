/**
 * Results section component for displaying completed executive brief results.
 *
 * Shows completed tasks and their results using the TaskResults component.
 * Handles empty states when no completed tasks are available and provides
 * a clean interface for result viewing and task selection.
 *
 * @param completedTasks - Array of completed tasks with results
 * @param selectedTask - Currently selected task for detailed view
 * @param onSelectTask - Callback when a task is selected for viewing
 * @returns {JSX.Element} Results display interface with task selection
 */

import React from 'react';
import { Eye } from 'lucide-react';
import { TaskResults } from '../TaskResults';
import type { TaskStatusInfo } from '../../services/types';

interface ResultsSectionProps {
  completedTasks: TaskStatusInfo[];
  selectedTask: TaskStatusInfo | null;
  onSelectTask: (task: TaskStatusInfo | null) => void;
}

export const ResultsSection: React.FC<ResultsSectionProps> = ({
  completedTasks,
  selectedTask,
  onSelectTask
}) => {
  return (
    <div className="space-y-4">
      <h2 className="text-xl font-semibold text-primary">Executive Brief Results</h2>

      {completedTasks.length === 0 ? (
        <div className="card text-center py-12">
          <Eye className="w-12 h-12 text-secondary mx-auto mb-4" />
          <h3 className="text-lg font-semibold text-primary mb-2">No Results Available</h3>
          <p className="text-secondary">
            Complete some tasks to see results here.
          </p>
        </div>
      ) : (
        <TaskResults
          tasks={completedTasks}
          selectedTask={selectedTask}
          onSelectTask={onSelectTask}
        />
      )}
    </div>
  );
};