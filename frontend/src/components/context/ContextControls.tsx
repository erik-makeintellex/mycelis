/**
 * Control panel component for MCP Context Viewer with action buttons and settings.
 *
 * Provides interactive controls for managing the context viewer including
 * demo mode, live updates, help toggle, and auto-scroll settings. Handles
 * WebSocket connection state and user preferences for viewing behavior.
 *
 * @param isConnected - Whether WebSocket is connected for live updates
 * @param autoScroll - Whether to auto-scroll to new content
 * @param showExplanation - Whether help section is currently visible
 * @param onAddMockTurn - Callback to add demo content
 * @param onToggleLive - Callback to toggle live WebSocket connection
 * @param onToggleHelp - Callback to show/hide help section
 * @param onAutoScrollChange - Callback when auto-scroll setting changes
 * @returns {JSX.Element} Control panel with interactive buttons and settings
 */

import React from 'react';
import {
  PlayIcon,
  PauseIcon,
  PlusIcon,
  InformationCircleIcon
} from '@heroicons/react/24/outline';
import { Card, CardContent } from '../ui/Card';

interface ContextControlsProps {
  isConnected: boolean;
  autoScroll: boolean;
  showExplanation: boolean;
  onAddMockTurn: () => void;
  onToggleLive: () => void;
  onToggleHelp: () => void;
  onAutoScrollChange: (enabled: boolean) => void;
}

export const ContextControls: React.FC<ContextControlsProps> = ({
  isConnected,
  autoScroll,
  showExplanation,
  onAddMockTurn,
  onToggleLive,
  onToggleHelp,
  onAutoScrollChange
}) => {
  return (
    <Card className="mb-6">
      <CardContent>
        <div className="flex flex-wrap items-center gap-3">
          <button
            onClick={onAddMockTurn}
            className="btn btn-secondary"
            title="Add a demo step to see how it works"
          >
            <PlusIcon className="w-4 h-4" style={{ width: '16px', height: '16px', minWidth: '16px', minHeight: '16px' }} />
            Add Demo Step
          </button>

          <button
            onClick={onToggleLive}
            className={`btn ${isConnected ? 'btn-primary' : 'btn-secondary'}`}
            title={isConnected ? 'Disconnect from live updates' : 'Connect to see live agent work'}
          >
            {isConnected ? (
              <>
                <PauseIcon className="w-4 h-4" style={{ width: '16px', height: '16px', minWidth: '16px', minHeight: '16px' }} />
                Stop Live Updates
              </>
            ) : (
              <>
                <PlayIcon className="w-4 h-4" style={{ width: '16px', height: '16px', minWidth: '16px', minHeight: '16px' }} />
                Watch Live
              </>
            )}
          </button>

          {!showExplanation && (
            <button
              onClick={onToggleHelp}
              className="btn btn-ghost"
              title="Show help information"
            >
              <InformationCircleIcon className="w-4 h-4" style={{ width: '16px', height: '16px', minWidth: '16px', minHeight: '16px' }} />
              Show Help
            </button>
          )}

          <div className="flex items-center gap-2 ml-auto">
            <label className="flex items-center gap-2 text-sm text-secondary">
              <input
                type="checkbox"
                checked={autoScroll}
                onChange={(e) => onAutoScrollChange(e.target.checked)}
                className="rounded border-navy-medium bg-navy-deep text-blue-electric focus:ring-blue-electric"
              />
              Auto-scroll to new steps
            </label>
          </div>
        </div>
      </CardContent>
    </Card>
  );
};