/**
 * Header component for MCP Context Viewer with task information and status.
 *
 * Displays task metadata, execution status, and key metrics for the current
 * MCP document being viewed. Provides at-a-glance information about task
 * progress and completion state with clear visual indicators.
 *
 * @param document - MCP document containing task metadata and execution state
 * @returns {JSX.Element} Header with task information and status indicators
 */

import React from 'react';
import {
  CheckCircleIcon,
  ClockIcon,
  ExclamationTriangleIcon,
  InformationCircleIcon,
  CpuChipIcon
} from '@heroicons/react/24/outline';
import { Card, CardContent } from '../ui/Card';
import { McpDocument } from '../../utils/mockMcpData';

interface ContextHeaderProps {
  document: McpDocument;
}

export const ContextHeader: React.FC<ContextHeaderProps> = ({ document }) => {
  const getStatusIcon = (status: string) => {
    switch (status) {
      case 'completed':
        return <CheckCircleIcon className="w-5 h-5 text-green-400" />;
      case 'in_progress':
        return <ClockIcon className="w-5 h-5 text-blue-electric animate-pulse" />;
      case 'error':
        return <ExclamationTriangleIcon className="w-5 h-5 text-red-400" />;
      default:
        return <ClockIcon className="w-5 h-5 text-secondary" />;
    }
  };

  const getStatusColor = (status: string) => {
    switch (status) {
      case 'completed':
        return 'text-green-400';
      case 'in_progress':
        return 'text-blue-electric';
      case 'error':
        return 'text-red-400';
      default:
        return 'text-secondary';
    }
  };

  const getStatusText = (status: string) => {
    switch (status) {
      case 'completed':
        return 'Task Complete';
      case 'in_progress':
        return 'AI Agents Working...';
      case 'error':
        return 'Error Occurred';
      default:
        return 'Ready to Start';
    }
  };

  return (
    <Card className="mb-6">
      <CardContent>
        <div className="flex items-center gap-3 mb-4">
          <div className="w-8 h-8 rounded-xl bg-blue-electric/20 flex items-center justify-center">
            <CpuChipIcon className="w-4 h-4 text-blue-electric" style={{ width: '16px', height: '16px', minWidth: '16px', minHeight: '16px' }} />
          </div>
          <div>
            <h1 className="text-2xl font-bold text-primary">AI Agent Conversation Viewer</h1>
            <p className="text-secondary">Watch AI agents work together to complete your tasks</p>
          </div>
        </div>

        {/* Task Info */}
        <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
          <div className="bg-navy-medium/50 rounded-lg p-4">
            <div className="flex items-center gap-2 mb-2">
              {getStatusIcon(document.execution_state.completion_status)}
              <span className="font-medium text-primary">Status</span>
            </div>
            <p className={`text-sm ${getStatusColor(document.execution_state.completion_status)}`}>
              {getStatusText(document.execution_state.completion_status)}
            </p>
          </div>

          <div className="bg-navy-medium/50 rounded-lg p-4">
            <div className="flex items-center gap-2 mb-2">
              <InformationCircleIcon className="w-5 h-5 text-blue-electric" />
              <span className="font-medium text-primary">Task Type</span>
            </div>
            <p className="text-sm text-secondary">{document.task_metadata.title}</p>
          </div>

          <div className="bg-navy-medium/50 rounded-lg p-4">
            <div className="flex items-center gap-2 mb-2">
              <CheckCircleIcon className="w-5 h-5 text-green-400" />
              <span className="font-medium text-primary">Steps Completed</span>
            </div>
            <p className="text-sm text-secondary">{document.turns.length} conversation steps</p>
          </div>
        </div>
      </CardContent>
    </Card>
  );
};