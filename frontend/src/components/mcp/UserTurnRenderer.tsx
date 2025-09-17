/**
 * User turn renderer component for displaying user input in MCP documents.
 *
 * Renders user turns with proper styling, user icon, and timestamp display.
 * Part of the MCP document visualization system for showing agent conversations.
 *
 * @param turn - User turn data to render
 * @returns {JSX.Element} Formatted user turn display
 */

import React from 'react';
import { UserIcon } from '@heroicons/react/24/outline';
import { MockMcpDocument } from '../../pages/AgentValidation';

interface TurnRendererProps {
  turn: MockMcpDocument['turns'][0];
}

export const UserTurnRenderer: React.FC<TurnRendererProps> = ({ turn }) => {
  return (
    <div className="flex items-start gap-3">
      <div className="flex-shrink-0 w-8 h-8 rounded-full bg-blue-electric flex items-center justify-center">
        <UserIcon className="w-4 h-4 text-navy-deep" />
      </div>
      <div className="flex-1 bg-navy-medium/30 rounded-lg p-3">
        <div className="flex items-center gap-2 mb-2">
          <span className="text-blue-electric font-semibold text-sm">User</span>
          <span className="text-xs text-secondary opacity-75">
            {new Date(turn.timestamp).toLocaleTimeString()}
          </span>
        </div>
        <p className="text-primary text-sm leading-relaxed">{turn.content}</p>
      </div>
    </div>
  );
};