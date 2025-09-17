/**
 * Timeline component for displaying MCP conversation turns in chronological order.
 *
 * Renders the conversation timeline with individual turns, step explanations,
 * and connection indicators. Handles both empty states for demo and live modes,
 * as well as live update indicators and error states for WebSocket connections.
 *
 * @param document - MCP document containing turns to display
 * @param timelineRef - Ref for scrolling control
 * @param taskIdFromUrl - Task ID from URL for live mode detection
 * @param isConnected - WebSocket connection status
 * @param wsError - WebSocket error message if any
 * @param onAddMockTurn - Callback to add demo content
 * @returns {JSX.Element} Timeline with conversation turns and status indicators
 */

import React from 'react';
import {
  PlusIcon,
  ArrowPathIcon,
  ExclamationTriangleIcon,
  CpuChipIcon
} from '@heroicons/react/24/outline';
import { Card, CardHeader, CardContent } from '../ui/Card';
import { McpTurnRenderer } from '../McpTurnRenderer';
import { McpDocument } from '../../utils/mockMcpData';

interface ContextTimelineProps {
  document: McpDocument;
  timelineRef: React.RefObject<HTMLDivElement>;
  taskIdFromUrl: string | null;
  isConnected: boolean;
  wsError: string | null;
  onAddMockTurn: () => void;
}

export const ContextTimeline: React.FC<ContextTimelineProps> = ({
  document,
  timelineRef,
  taskIdFromUrl,
  isConnected,
  wsError,
  onAddMockTurn
}) => {
  const getStepExplanation = (turnType: string) => {
    switch (turnType) {
      case 'user':
        return 'Your request starts the process';
      case 'assistant':
        return 'AI agent analyzes and responds';
      case 'tool_code':
        return 'Agent uses a tool to gather information';
      case 'tool_output':
        return 'Tool provides results back to agent';
      default:
        return 'Processing step';
    }
  };

  return (
    <Card>
      <CardHeader>
        <h2 className="text-lg font-semibold text-primary mb-2">AI Agent Conversation</h2>
        <p className="text-sm text-secondary">Follow the step-by-step process as agents work on your task</p>
      </CardHeader>
      <CardContent>
        <div
          ref={timelineRef}
          className="flex flex-col space-y-6 max-h-96 overflow-y-auto pr-2"
        >
          {document.turns.length === 0 ? (
            <div className="text-center py-12">
              <div className="w-16 h-16 rounded-full bg-blue-electric/10 flex items-center justify-center mx-auto mb-4">
                <CpuChipIcon className="w-8 h-8 text-blue-electric" />
              </div>
              {taskIdFromUrl ? (
                // Live task empty state
                <>
                  <h3 className="text-lg font-medium text-primary mb-2">
                    {isConnected ? 'Waiting for AI agents to start...' : 'Connecting to live task...'}
                  </h3>
                  <p className="text-secondary mb-4">
                    {isConnected
                      ? 'Your Executive Brief team is being deployed. Conversation will appear here as agents begin working.'
                      : 'Establishing connection to monitor your task in real-time.'
                    }
                  </p>
                  {isConnected && (
                    <div className="flex items-center justify-center text-sm text-blue-electric">
                      <ArrowPathIcon className="w-4 h-4 animate-spin mr-2" />
                      Connected - Watching for agent activity
                    </div>
                  )}
                </>
              ) : (
                // Demo mode empty state
                <>
                  <h3 className="text-lg font-medium text-primary mb-2">No conversation yet</h3>
                  <p className="text-secondary mb-4">Start by adding a demo step or connecting to a live task</p>
                  <button
                    onClick={onAddMockTurn}
                    className="btn btn-primary"
                  >
                    <PlusIcon className="w-4 h-4" />
                    Try Demo
                  </button>
                </>
              )}
            </div>
          ) : (
            document.turns.map((turn, index) => (
              <Card
                key={turn.id}
                className="relative"
              >
                <CardContent>
                  {/* Step explanation */}
                  <div style={{ display: 'flex', alignItems: 'center', gap: '0.5rem', marginBottom: '0.5rem' }}>
                    <span style={{
                      fontSize: '0.75rem',
                      fontWeight: '500',
                      color: '#00BFFF',
                      backgroundColor: 'rgba(0, 191, 255, 0.1)',
                      padding: '0.25rem 0.75rem',
                      borderRadius: '9999px'
                    }}>
                      Step {index + 1}
                    </span>
                    <span style={{ fontSize: '0.75rem', color: '#8FA8CC' }}>
                      {getStepExplanation(turn.type)}
                    </span>
                  </div>

                  {/* Turn content */}
                  <div style={{ flex: '1' }}>
                    <McpTurnRenderer turn={turn} />
                  </div>
                </CardContent>

                {/* Timeline connector */}
                {index < document.turns.length - 1 && (
                  <div
                    style={{
                      position: 'absolute',
                      left: '50%',
                      bottom: '-1.5rem',
                      width: '2px',
                      height: '1.5rem',
                      background: 'linear-gradient(to bottom, #00BFFF, transparent)',
                      opacity: 0.3,
                      transform: 'translateX(-50%)',
                      zIndex: 10
                    }}
                  />
                )}
              </Card>
            ))
          )}
        </div>

        {/* Live indicator at bottom */}
        {isConnected && (
          <div className="flex items-center justify-center py-4 border-t border-navy-medium/30 mt-6">
            <div className="flex items-center gap-2 text-sm text-blue-electric">
              <ArrowPathIcon className="w-4 h-4 animate-spin" />
              Watching for new agent activity...
            </div>
          </div>
        )}

        {/* WebSocket error indicator */}
        {wsError && !isConnected && (
          <div className="flex items-center justify-center py-4 border-t border-navy-medium/30 mt-6">
            <div className="flex items-center gap-2 text-sm text-red-400">
              <ExclamationTriangleIcon className="w-4 h-4" />
              Connection failed: {wsError}
            </div>
          </div>
        )}
      </CardContent>
    </Card>
  );
};