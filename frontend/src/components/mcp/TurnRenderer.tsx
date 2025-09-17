/**
 * Turn renderer component that switches between different turn types.
 *
 * Routes turn rendering to appropriate specialized components based on turn role.
 * Supports user, assistant, tool_code, and tool_output turn types with fallback
 * for unknown types.
 *
 * @param turn - Turn data to render
 * @returns {JSX.Element} Rendered turn component based on role
 */

import React from 'react';
import { MockMcpDocument } from '../../pages/AgentValidation';
import { UserTurnRenderer } from './UserTurnRenderer';
import { AssistantTurnRenderer } from './AssistantTurnRenderer';
import { ToolCodeTurnRenderer } from './ToolCodeTurnRenderer';
import { ToolOutputTurnRenderer } from './ToolOutputTurnRenderer';

interface TurnRendererProps {
  turn: MockMcpDocument['turns'][0];
}

export const TurnRenderer: React.FC<TurnRendererProps> = ({ turn }) => {
  switch (turn.role) {
    case 'user':
      return <UserTurnRenderer turn={turn} />;
    case 'assistant':
      return <AssistantTurnRenderer turn={turn} />;
    case 'tool_code':
      return <ToolCodeTurnRenderer turn={turn} />;
    case 'tool_output':
      return <ToolOutputTurnRenderer turn={turn} />;
    default:
      return (
        <div className="bg-navy-medium/30 rounded-lg p-3">
          <p className="text-secondary text-sm">Unknown turn type: {turn.role}</p>
        </div>
      );
  }
};