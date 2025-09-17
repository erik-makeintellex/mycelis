/**
 * Tool code turn renderer component for displaying tool execution requests in MCP documents.
 *
 * Renders tool code turns showing the code being executed by agents, including
 * agent identification, tool name badges, and formatted code blocks. Used to
 * visualize tool usage in agent workflows.
 *
 * @param turn - Tool code turn data to render
 * @returns {JSX.Element} Formatted tool code turn display
 */

import React from 'react';
import { CodeBracketIcon } from '@heroicons/react/24/outline';
import { MockMcpDocument } from '../../pages/AgentValidation';

interface TurnRendererProps {
  turn: MockMcpDocument['turns'][0];
}

export const ToolCodeTurnRenderer: React.FC<TurnRendererProps> = ({ turn }) => {
  return (
    <div className="flex items-start gap-3">
      <div className="flex-shrink-0 w-8 h-8 rounded-full bg-navy-deep border border-blue-electric flex items-center justify-center">
        <CodeBracketIcon className="w-4 h-4 text-blue-electric" />
      </div>
      <div className="flex-1 bg-navy-medium/30 rounded-lg p-3">
        <div className="flex items-center gap-2 mb-2">
          <span className="text-primary font-semibold text-sm">
            {turn.agent} → Tool Execution
          </span>
          <span className="text-xs text-secondary opacity-75">
            {new Date(turn.timestamp).toLocaleTimeString()}
          </span>
          {turn.metadata?.tool_name && (
            <span className="px-2 py-1 bg-blue-electric/20 text-blue-electric text-xs rounded border border-blue-electric/30">
              {turn.metadata.tool_name}
            </span>
          )}
        </div>
        <div className="bg-navy-deep p-3 rounded-lg font-mono text-xs">
          <pre className="text-primary whitespace-pre-wrap overflow-x-auto">
            {turn.content}
          </pre>
        </div>
      </div>
    </div>
  );
};