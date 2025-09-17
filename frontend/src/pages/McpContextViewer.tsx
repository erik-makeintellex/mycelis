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
import { McpDocument, McpTurn, mockMcpDocument, additionalMockTurns } from '../utils/mockMcpData';
import { useMcpWebSocket } from '../services/websocket';
import { ContextHeader } from '../components/context/ContextHeader';
import { ContextHelp } from '../components/context/ContextHelp';
import { ContextControls } from '../components/context/ContextControls';
import { ContextTimeline } from '../components/context/ContextTimeline';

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

  // Clear WebSocket error when reconnecting
  useEffect(() => {
    if (isConnected && wsError) {
      setWsError(null);
    }
  }, [isConnected, wsError]);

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

  const handleToggleHelp = () => {
    setShowExplanation(true);
  };

  return (
    <div className="max-w-6xl mx-auto">
      <ContextHeader document={document} />

      <ContextHelp
        showExplanation={showExplanation}
        onToggle={setShowExplanation}
      />

      <ContextControls
        isConnected={isConnected}
        autoScroll={autoScroll}
        showExplanation={showExplanation}
        onAddMockTurn={handleAddMockTurn}
        onToggleLive={handleToggleLive}
        onToggleHelp={handleToggleHelp}
        onAutoScrollChange={setAutoScroll}
      />

      <ContextTimeline
        document={document}
        timelineRef={timelineRef}
        taskIdFromUrl={taskIdFromUrl}
        isConnected={isConnected}
        wsError={wsError}
        onAddMockTurn={handleAddMockTurn}
      />
    </div>
  );
};