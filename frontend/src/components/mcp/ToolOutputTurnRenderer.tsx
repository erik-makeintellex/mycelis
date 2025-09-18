/**
 * Tool output turn renderer component for displaying tool execution results in MCP documents.
 *
 * Renders tool output turns with success/error indicators, metadata display,
 * and formatted output content. Supports error highlighting and confidence
 * metrics for tool execution results.
 *
 * @param turn - Tool output turn data to render
 * @returns {JSX.Element} Formatted tool output turn display with metadata
 */

import React from 'react';
import { DocumentTextIcon } from '@heroicons/react/24/outline';
import { MockMcpDocument } from '../../pages/AgentValidation';

interface TurnRendererProps {
  turn: MockMcpDocument['turns'][0];
}

export const ToolOutputTurnRenderer: React.FC<TurnRendererProps> = ({ turn }) => {
  const hasError = turn.metadata?.error_type;

  return (
    <div className="flex items-start gap-3">
      <div className={`flex-shrink-0 w-8 h-8 rounded-full border flex items-center justify-center ${
        hasError
          ? 'bg-red-500/20 border-red-500/30'
          : 'bg-green-500/20 border-green-500/30'
      }`}>
        <DocumentTextIcon className={`w-4 h-4 ${hasError ? 'text-red-400' : 'text-green-400'}`} />
      </div>
      <div className="flex-1 bg-navy-medium/30 rounded-lg p-3">
        <div className="flex items-center gap-2 mb-2">
          <span className="text-primary font-semibold text-sm">
            Tool Output → {turn.agent}
          </span>
          <span className="text-xs text-secondary opacity-75">
            {new Date(turn.timestamp).toLocaleTimeString()}
          </span>
          {turn.metadata?.tool_name && (
            <span className={`px-2 py-1 text-xs rounded border ${
              hasError
                ? 'bg-red-500/20 text-red-400 border-red-500/30'
                : 'bg-green-500/20 text-green-400 border-green-500/30'
            }`}>
              {turn.metadata.tool_name}
            </span>
          )}
          {hasError && (
            <span className="px-2 py-1 bg-red-500/20 text-red-400 text-xs rounded border border-red-500/30">
              ERROR
            </span>
          )}
        </div>

        <div className="bg-navy-deep/50 p-3 rounded-lg">
          <pre className="text-secondary text-xs whitespace-pre-wrap overflow-x-auto font-mono">
            {typeof turn.content === 'string'
              ? turn.content
              : JSON.stringify(turn.content, null, 2)
            }
          </pre>
        </div>

        {/* Metadata indicators */}
        {turn.metadata && Object.keys(turn.metadata).length > 0 && (
          <div className="flex flex-wrap items-center gap-3 mt-3 text-xs">
            {turn.metadata.confidence && (
              <div className="flex items-center gap-1">
                <span className="text-secondary opacity-75">Confidence:</span>
                <span className="text-green-400">{Math.round(turn.metadata.confidence * 100)}%</span>
              </div>
            )}
            {turn.metadata.sources_count && (
              <div className="flex items-center gap-1">
                <span className="text-secondary opacity-75">Sources:</span>
                <span className="text-blue-electric">{turn.metadata.sources_count}</span>
              </div>
            )}
            {turn.metadata.error_type && (
              <div className="flex items-center gap-1">
                <span className="text-secondary opacity-75">Error Type:</span>
                <span className="text-red-400">{turn.metadata.error_type}</span>
              </div>
            )}
          </div>
        )}
      </div>
    </div>
  );
};