/**
 * WebSocket service for real-time MCP context updates and task monitoring.
 *
 * Provides a robust WebSocket client for streaming MCP (Model Context Protocol)
 * document turns and task status updates from the backend. Includes automatic
 * reconnection with exponential backoff, message type handling, and React
 * integration hooks for seamless UI updates.
 *
 * Key Features:
 * - Real-time streaming of MCP document turns and context updates
 * - Automatic reconnection with configurable retry limits and exponential backoff
 * - Type-safe message handling for different WebSocket event types
 * - React hook integration for component lifecycle management
 * - Connection state management and error handling
 * - Support for task status monitoring and live workflow visualization
 *
 * The WebSocket service enables the MCP Context Viewer to display live
 * turn-by-turn progress as agents execute workflows, supporting the
 * Four Pillars architecture's real-time monitoring requirements.
 */

import React from 'react';
import { McpTurn } from '../utils/mockMcpData';

export interface WebSocketMessage {
  type: 'turn_added' | 'context_updated' | 'task_status_changed' | 'error';
  task_id: string;
  data: any;
  timestamp: string;
}

export interface McpWebSocketOptions {
  taskId: string;
  onTurnAdded?: (turn: McpTurn) => void;
  onContextUpdated?: (context: any) => void;
  onStatusChanged?: (status: any) => void;
  onError?: (error: Error) => void;
  onConnectionChange?: (connected: boolean) => void;
}

/**
 * WebSocket client for real-time MCP document streaming and task monitoring.
 *
 * Manages WebSocket connections to the backend with automatic reconnection,
 * message handling, and event distribution. Provides reliable real-time
 * communication for live workflow monitoring and MCP context updates.
 *
 * Key Features:
 * - Automatic reconnection with exponential backoff strategy
 * - Type-safe message parsing and event handling
 * - Connection state tracking and error reporting
 * - Graceful cleanup and intentional disconnection support
 * - Support for multiple message types (turn_added, context_updated, etc.)
 *
 * @example
 * ```typescript
 * const client = new McpWebSocketClient({
 *   taskId: 'task-123',
 *   onTurnAdded: (turn) => console.log('New turn:', turn),
 *   onConnectionChange: (connected) => setConnected(connected)
 * });
 * client.connect();
 * ```
 */
export class McpWebSocketClient {
  private ws: WebSocket | null = null;
  private options: McpWebSocketOptions;
  private reconnectAttempts = 0;
  private maxReconnectAttempts = 5;
  private reconnectDelay = 1000; // Start with 1 second
  private isIntentionallyClosed = false;

  constructor(options: McpWebSocketOptions) {
    this.options = options;
  }

  connect(): void {
    if (this.ws?.readyState === WebSocket.OPEN) {
      return; // Already connected
    }

    const wsUrl = this.buildWebSocketUrl();
    console.log(`[MCP WebSocket] Connecting to ${wsUrl}`);

    try {
      this.ws = new WebSocket(wsUrl);
      this.setupEventHandlers();
    } catch (error) {
      console.error('[MCP WebSocket] Connection failed:', error);
      this.options.onError?.(error as Error);
    }
  }

  disconnect(): void {
    this.isIntentionallyClosed = true;
    this.reconnectAttempts = this.maxReconnectAttempts; // Prevent reconnection
    
    if (this.ws) {
      this.ws.close();
      this.ws = null;
    }
    
    this.options.onConnectionChange?.(false);
    console.log('[MCP WebSocket] Disconnected');
  }

  isConnected(): boolean {
    return this.ws?.readyState === WebSocket.OPEN;
  }

  private buildWebSocketUrl(): string {
    const protocol = window.location.protocol === 'https:' ? 'wss:' : 'ws:';
    const host = import.meta.env?.VITE_WS_HOST || window.location.host.replace(/:\d+$/, ':9000');
    return `${protocol}//${host}/ws/tasks/${this.options.taskId}`;
  }

  private setupEventHandlers(): void {
    if (!this.ws) return;

    this.ws.onopen = () => {
      console.log('[MCP WebSocket] Connected');
      this.reconnectAttempts = 0;
      this.reconnectDelay = 1000;
      this.options.onConnectionChange?.(true);
    };

    this.ws.onmessage = (event) => {
      try {
        const message: WebSocketMessage = JSON.parse(event.data);
        this.handleMessage(message);
      } catch (error) {
        console.error('[MCP WebSocket] Failed to parse message:', error, event.data);
        this.options.onError?.(error as Error);
      }
    };

    this.ws.onerror = (event) => {
      console.error('[MCP WebSocket] Error:', event);
      this.options.onError?.(new Error('WebSocket connection error'));
    };

    this.ws.onclose = (event) => {
      console.log('[MCP WebSocket] Closed:', event.code, event.reason);
      this.ws = null;
      this.options.onConnectionChange?.(false);
      
      // Attempt to reconnect unless intentionally closed
      if (!this.isIntentionallyClosed && this.reconnectAttempts < this.maxReconnectAttempts) {
        this.scheduleReconnect();
      }
    };
  }

  private handleMessage(message: WebSocketMessage): void {
    console.log('[MCP WebSocket] Received message:', message);

    switch (message.type) {
      case 'turn_added':
        if (this.options.onTurnAdded) {
          const turn: McpTurn = {
            id: message.data.id || `turn-${Date.now()}`,
            type: message.data.type,
            timestamp: message.data.timestamp || message.timestamp,
            agent: message.data.agent,
            content: message.data.content,
            metadata: message.data.metadata
          };
          this.options.onTurnAdded(turn);
        }
        break;

      case 'context_updated':
        this.options.onContextUpdated?.(message.data);
        break;

      case 'task_status_changed':
        this.options.onStatusChanged?.(message.data);
        break;

      case 'error':
        this.options.onError?.(new Error(message.data.message || 'WebSocket error'));
        break;

      default:
        console.warn('[MCP WebSocket] Unknown message type:', message.type);
    }
  }

  private scheduleReconnect(): void {
    this.reconnectAttempts++;
    const delay = Math.min(this.reconnectDelay * Math.pow(2, this.reconnectAttempts - 1), 30000);
    
    console.log(`[MCP WebSocket] Scheduling reconnect attempt ${this.reconnectAttempts}/${this.maxReconnectAttempts} in ${delay}ms`);
    
    setTimeout(() => {
      if (!this.isIntentionallyClosed && this.reconnectAttempts <= this.maxReconnectAttempts) {
        console.log(`[MCP WebSocket] Reconnect attempt ${this.reconnectAttempts}`);
        this.connect();
      }
    }, delay);
  }
}

/**
 * Factory function for creating MCP WebSocket clients
 */
export const createMcpWebSocket = (options: McpWebSocketOptions): McpWebSocketClient => {
  return new McpWebSocketClient(options);
};

/**
 * Hook for managing WebSocket connections in React components
 */
export const useMcpWebSocket = (options: McpWebSocketOptions) => {
  const [isConnected, setIsConnected] = React.useState(false);
  const [error, setError] = React.useState<Error | null>(null);
  const wsClient = React.useRef<McpWebSocketClient | null>(null);

  React.useEffect(() => {
    // Create WebSocket client with enhanced options
    wsClient.current = createMcpWebSocket({
      ...options,
      onConnectionChange: (connected) => {
        setIsConnected(connected);
        if (connected) {
          setError(null); // Clear errors on successful connection
        }
        options.onConnectionChange?.(connected);
      },
      onError: (err) => {
        setError(err);
        options.onError?.(err);
      }
    });

    // Cleanup on unmount
    return () => {
      if (wsClient.current) {
        wsClient.current.disconnect();
        wsClient.current = null;
      }
    };
  }, [options.taskId]); // Reconnect if task ID changes

  const connect = React.useCallback(() => {
    wsClient.current?.connect();
  }, []);

  const disconnect = React.useCallback(() => {
    wsClient.current?.disconnect();
  }, []);

  return {
    connect,
    disconnect,
    isConnected,
    error,
    wsClient: wsClient.current
  };
};