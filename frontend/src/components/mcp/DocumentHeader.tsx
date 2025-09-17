/**
 * Document header component for MCP document display.
 *
 * Shows document metadata including task title, ID, status, and expandable
 * detailed information. Provides status indicators and document statistics
 * for comprehensive document overview.
 *
 * @param document - MCP document data
 * @param showMetadata - Whether to show expanded metadata
 * @param onToggleMetadata - Callback to toggle metadata display
 * @returns {JSX.Element} Document header with metadata controls
 */

import React from 'react';
import { InformationCircleIcon } from '@heroicons/react/24/outline';
import { MockMcpDocument } from '../../pages/AgentValidation';

interface DocumentHeaderProps {
  document: MockMcpDocument;
  showMetadata: boolean;
  onToggleMetadata: () => void;
}

export const DocumentHeader: React.FC<DocumentHeaderProps> = ({
  document,
  showMetadata,
  onToggleMetadata
}) => {
  const getStatusColor = (status: string): string => {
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

  const getStatusText = (status: string): string => {
    switch (status) {
      case 'completed':
        return 'Completed';
      case 'in_progress':
        return 'In Progress';
      case 'error':
        return 'Error';
      default:
        return 'Unknown';
    }
  };

  return (
    <div className="bg-navy-medium/30 rounded-lg p-4">
      <div className="flex items-center justify-between mb-2">
        <h3 className="font-medium text-primary text-sm">{document.task_title}</h3>
        <button
          onClick={onToggleMetadata}
          className="text-xs text-blue-electric hover:text-blue-electric/80 flex items-center gap-1"
        >
          <InformationCircleIcon className="w-3 h-3" />
          {showMetadata ? 'Hide' : 'Show'} Details
        </button>
      </div>

      <div className="flex items-center justify-between text-xs">
        <div className="flex items-center gap-2">
          <span className="text-secondary">Task ID:</span>
          <code className="text-blue-electric font-mono">{document.task_id}</code>
        </div>
        <div className="flex items-center gap-1">
          <span className="text-secondary">Status:</span>
          <span className={getStatusColor(document.execution_state.status)}>
            {getStatusText(document.execution_state.status)}
          </span>
        </div>
      </div>

      {showMetadata && (
        <div className="mt-3 pt-3 border-t border-navy-medium/30 space-y-1 text-xs">
          <div className="flex items-center justify-between">
            <span className="text-secondary">Document ID:</span>
            <code className="text-blue-electric font-mono">{document.id}</code>
          </div>
          <div className="flex items-center justify-between">
            <span className="text-secondary">Total Turns:</span>
            <span className="text-primary">{document.turns.length}</span>
          </div>
          {document.execution_state.current_agent && (
            <div className="flex items-center justify-between">
              <span className="text-secondary">Current Agent:</span>
              <span className="text-primary">{document.execution_state.current_agent}</span>
            </div>
          )}
        </div>
      )}
    </div>
  );
};