/**
 * MCP Context Viewer for real-time visualization of agent workflow execution.
 *
 * Provides a comprehensive interface for monitoring MCP (Model Context Protocol)
 * document turns as agents execute workflows in real-time. Supports live
 * WebSocket connections for streaming updates and includes both demo and
 * live mode capabilities for development and production use.
 *
 * Key Features:
 * - Real-time MCP document turn visualization with WebSocket streaming
 * - Support for demo mode with mock data and live mode with actual tasks
 * - Turn-by-turn timeline showing agent reasoning, tool usage, and outputs
 * - Auto-scrolling and manual navigation through conversation history
 * - Status indicators for task progress and connection state
 * - Integration with task management API for live workflow monitoring
 *
 * The viewer implements Pillar I (MCP) of the Four Pillars architecture by
 * providing transparent visualization of agent thought processes and actions,
 * enabling human-in-the-loop oversight and debugging capabilities.
 *
 * @returns {JSX.Element} Interactive MCP context viewing interface
 */

import React, { useState, useRef, useEffect, useCallback } from 'react';
import { useSearchParams } from 'react-router-dom';
import { 
  PlayIcon, 
  PauseIcon, 
  PlusIcon,
  ArrowPathIcon,
  CheckCircleIcon,
  ClockIcon,
  ExclamationTriangleIcon,
  InformationCircleIcon,
  LightBulbIcon,
  CpuChipIcon
} from '@heroicons/react/24/outline';
import { McpTurnRenderer } from '../components/McpTurnRenderer';
import { McpDocument, McpTurn, mockMcpDocument, additionalMockTurns } from '../utils/mockMcpData';
import { useMcpWebSocket } from '../services/websocket';

export const McpContextViewer: React.FC = () => {
  const [searchParams] = useSearchParams();
  const taskIdFromUrl = searchParams.get('taskId');
  
  // Initialize document with task ID from URL if available
  const [document, setDocument] = useState<McpDocument>({
    ...mockMcpDocument,
    task_id: taskIdFromUrl || mockMcpDocument.task_id,
    task_metadata: taskIdFromUrl
      ? {
          ...mockMcpDocument.task_metadata,
          title: 'Executive Brief - Live Task',
          task_type: 'executive_brief'
        }
      : mockMcpDocument.task_metadata,
    turns: taskIdFromUrl ? [] : mockMcpDocument.turns // Start with empty turns for live tasks
  });
  const [autoScroll, setAutoScroll] = useState(true);
  const [wsError, setWsError] = useState<string | null>(null);
  const [showExplanation, setShowExplanation] = useState(!taskIdFromUrl); // Hide explanation for live tasks initially
  const timelineRef = useRef<HTMLDivElement>(null);

  // WebSocket integration for real-time updates
  const { connect, disconnect, isConnected } = useMcpWebSocket({
    taskId: taskIdFromUrl || document.task_id,
    onTurnAdded: useCallback((turn: McpTurn) => {
      setDocument(prev => ({
        ...prev,
        turns: [...prev.turns, turn]
      }));
    }, []),
    onStatusChanged: useCallback((status: any) => {
      setDocument(prev => ({
        ...prev,
        execution_state: {
          ...prev.execution_state,
          ...status
        }
      }));
    }, []),
    onError: useCallback((err: Error) => {
      setWsError(err.message);
      console.error('[MCP Context Viewer] WebSocket error:', err);
    }, [])
  });

  // Auto-connect to WebSocket for live tasks from URL
  useEffect(() => {
    if (taskIdFromUrl && !isConnected) {
      console.log('[MCP Context Viewer] Auto-connecting to live task:', taskIdFromUrl);
      connect();
    }
  }, [taskIdFromUrl, isConnected, connect]);

  // Scroll to bottom when new turns are added
  useEffect(() => {
    if (autoScroll && timelineRef.current) {
      timelineRef.current.scrollTop = timelineRef.current.scrollHeight;
    }
  }, [document.turns, autoScroll]);

  const handleAddMockTurn = () => {
    if (additionalMockTurns.length > 0) {
      const newTurn = additionalMockTurns[0];
      setDocument(prev => ({
        ...prev,
        turns: [...prev.turns, { 
          ...newTurn, 
          id: `turn-${Date.now()}`,
          timestamp: new Date().toISOString() 
        }]
      }));
    }
  };

  const handleToggleLive = () => {
    if (isConnected) {
      disconnect();
      setWsError(null);
    } else {
      connect();
    }
  };

  // Clear WebSocket error when reconnecting
  useEffect(() => {
    if (isConnected && wsError) {
      setWsError(null);
    }
  }, [isConnected, wsError]);

  const getStatusIcon = (status: string) => {
    switch (status) {
      case 'completed':
        return <CheckCircleIcon className="w-5 h-5 text-green-400" style={{width: '1.25rem', height: '1.25rem'}} />;
      case 'in_progress':
        return <ClockIcon className="w-5 h-5 text-blue-electric animate-pulse" style={{width: '1.25rem', height: '1.25rem'}} />;
      case 'error':
        return <ExclamationTriangleIcon className="w-5 h-5 text-red-400" style={{width: '1.25rem', height: '1.25rem'}} />;
      default:
        return <ClockIcon className="w-5 h-5 text-secondary" style={{width: '1.25rem', height: '1.25rem'}} />;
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
    <div className="max-w-6xl mx-auto">
        
        {/* Header with User-Friendly Title */}
        <div className="card mb-6">
          <div className="flex items-center gap-3 mb-4">
            <div className="w-12 h-12 rounded-xl bg-blue-electric/20 flex items-center justify-center">
              <CpuChipIcon className="w-6 h-6 text-blue-electric" style={{width: '1.5rem', height: '1.5rem'}} />
            </div>
            <div>
              <h1 className="text-2xl font-bold text-primary">AI Agent Conversation Viewer</h1>
              <p className="text-secondary">Watch AI agents work together to complete your tasks</p>
            </div>
          </div>

          {/* Help Section */}
          {showExplanation && (
            <div className="bg-blue-electric/5 border border-blue-electric/20 rounded-lg p-4 mb-4">
              <div className="flex items-start gap-3">
                <LightBulbIcon className="w-5 h-5 text-blue-electric mt-0.5" style={{width: '1.25rem', height: '1.25rem'}} />
                <div className="flex-1">
                  <h3 className="font-semibold text-blue-electric mb-2">How to Read This View</h3>
                  <div className="text-sm text-secondary space-y-2">
                    <p>• <strong className="text-blue-electric">Blue messages:</strong> Your requests and inputs</p>
                    <p>• <strong className="text-primary">White messages:</strong> AI agent responses and analysis</p>
                    <p>• <strong className="text-blue-electric">Code blocks:</strong> Tools being used (web search, file writing, etc.)</p>
                    <p>• <strong className="text-green-400">Green messages:</strong> Results from tools and final outputs</p>
                  </div>
                  <button
                    onClick={() => setShowExplanation(false)}
                    className="text-xs text-blue-electric hover:text-blue-electric/80 mt-2 underline"
                  >
                    Hide this help
                  </button>
                </div>
              </div>
            </div>
          )}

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
                <InformationCircleIcon className="w-5 h-5 text-blue-electric" style={{width: '1.25rem', height: '1.25rem'}} />
                <span className="font-medium text-primary">Task Type</span>
              </div>
              <p className="text-sm text-secondary">{document.task_metadata.title}</p>
            </div>

            <div className="bg-navy-medium/50 rounded-lg p-4">
              <div className="flex items-center gap-2 mb-2">
                <CheckCircleIcon className="w-5 h-5 text-green-400" style={{width: '1.25rem', height: '1.25rem'}} />
                <span className="font-medium text-primary">Steps Completed</span>
              </div>
              <p className="text-sm text-secondary">{document.turns.length} conversation steps</p>
            </div>
          </div>
        </div>

        {/* Controls */}
        <div className="card mb-6">
          <div className="flex flex-wrap items-center gap-3">
            <button
              onClick={handleAddMockTurn}
              className="btn btn-secondary"
              title="Add a demo step to see how it works"
            >
              <PlusIcon className="w-4 h-4" style={{width: '1rem', height: '1rem'}} />
              Add Demo Step
            </button>
            
            <button
              onClick={handleToggleLive}
              className={`btn ${isConnected ? 'btn-primary' : 'btn-secondary'}`}
              title={isConnected ? 'Disconnect from live updates' : 'Connect to see live agent work'}
            >
              {isConnected ? (
                <>
                  <PauseIcon className="w-4 h-4" style={{width: '1rem', height: '1rem'}} />
                  Stop Live Updates
                </>
              ) : (
                <>
                  <PlayIcon className="w-4 h-4" style={{width: '1rem', height: '1rem'}} />
                  Watch Live
                </>
              )}
            </button>

            {!showExplanation && (
              <button
                onClick={() => setShowExplanation(true)}
                className="btn btn-ghost"
                title="Show help information"
              >
                <InformationCircleIcon className="w-4 h-4" style={{width: '1rem', height: '1rem'}} />
                Show Help
              </button>
            )}

            <div className="flex items-center gap-2 ml-auto">
              <label className="flex items-center gap-2 text-sm text-secondary">
                <input
                  type="checkbox"
                  checked={autoScroll}
                  onChange={(e) => setAutoScroll(e.target.checked)}
                  className="rounded border-navy-medium bg-navy-deep text-blue-electric focus:ring-blue-electric"
                />
                Auto-scroll to new steps
              </label>
            </div>
          </div>
        </div>

        {/* Conversation Timeline */}
        <div className="card">
          <div className="mb-4">
            <h2 className="text-lg font-semibold text-primary mb-2">AI Agent Conversation</h2>
            <p className="text-sm text-secondary">Follow the step-by-step process as agents work on your task</p>
          </div>
          
          <div
            ref={timelineRef}
            style={{
              display: 'flex',
              flexDirection: 'column',
              gap: '2rem',
              maxHeight: '600px',
              overflowY: 'auto',
              paddingRight: '0.5rem'
            }}
          >
            {document.turns.length === 0 ? (
              <div className="text-center py-12">
                <div className="w-16 h-16 rounded-full bg-blue-electric/10 flex items-center justify-center mx-auto mb-4">
                  <CpuChipIcon className="w-8 h-8 text-blue-electric" style={{width: '2rem', height: '2rem'}} />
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
                        <ArrowPathIcon className="w-4 h-4 animate-spin mr-2" style={{width: '1rem', height: '1rem'}} />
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
                      onClick={handleAddMockTurn}
                      className="btn btn-primary"
                    >
                      <PlusIcon className="w-4 h-4" style={{width: '1rem', height: '1rem'}} />
                      Try Demo
                    </button>
                  </>
                )}
              </div>
            ) : (
              document.turns.map((turn, index) => (
                <div
                  key={turn.id}
                  style={{
                    display: 'flex',
                    flexDirection: 'column',
                    gap: '0.75rem',
                    padding: '1.5rem',
                    backgroundColor: '#0D1A2E',
                    borderRadius: '0.75rem',
                    border: '1px solid #2D4A6B',
                    position: 'relative'
                  }}
                >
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
                        transform: 'translateX(-50%)'
                      }}
                    />
                  )}
                </div>
              ))
            )}
          </div>

          {/* Live indicator at bottom */}
          {isConnected && (
            <div className="flex items-center justify-center py-4 border-t border-navy-medium/30 mt-6">
              <div className="flex items-center gap-2 text-sm text-blue-electric">
                <ArrowPathIcon className="w-4 h-4 animate-spin" style={{width: '1rem', height: '1rem'}} />
                Watching for new agent activity...
              </div>
            </div>
          )}

          {/* WebSocket error indicator */}
          {wsError && !isConnected && (
            <div className="flex items-center justify-center py-4 border-t border-navy-medium/30 mt-6">
              <div className="flex items-center gap-2 text-sm text-red-400">
                <ExclamationTriangleIcon className="w-4 h-4" style={{width: '1rem', height: '1rem'}} />
                Connection failed: {wsError}
              </div>
            </div>
          )}
        </div>
    </div>
  );
};