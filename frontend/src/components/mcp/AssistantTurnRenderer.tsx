/**
 * Assistant turn renderer component for displaying AI agent responses in MCP documents.
 *
 * Renders assistant turns with agent identification, response content, and optional
 * internal monologue display. Supports expandable internal monologue for debugging
 * and understanding agent reasoning processes.
 *
 * @param turn - Assistant turn data to render
 * @returns {JSX.Element} Formatted assistant turn display with optional monologue
 */

import React, { useState } from 'react';
import { CpuChipIcon, EyeIcon, EyeSlashIcon } from '@heroicons/react/24/outline';
import { MockMcpDocument } from '../../pages/AgentValidation';

interface TurnRendererProps {
  turn: MockMcpDocument['turns'][0];
}

export const AssistantTurnRenderer: React.FC<TurnRendererProps> = ({ turn }) => {
  const [showInternalMonologue, setShowInternalMonologue] = useState(true);

  return (
    <div className="flex items-start gap-3">
      <div className="flex-shrink-0 w-8 h-8 rounded-full bg-navy-medium border border-blue-electric flex items-center justify-center">
        <CpuChipIcon className="w-4 h-4 text-blue-electric" />
      </div>
      <div className="flex-1 bg-navy-medium/30 rounded-lg p-3">
        <div className="flex items-center gap-2 mb-2">
          <span className="text-primary font-semibold text-sm">
            {turn.agent || 'Assistant'}
          </span>
          <span className="text-xs text-secondary opacity-75">
            {new Date(turn.timestamp).toLocaleTimeString()}
          </span>
        </div>
        <p className="text-secondary text-sm leading-relaxed mb-3">
          {typeof turn.content === 'string'
            ? turn.content
            : turn.content?.response || JSON.stringify(turn.content, null, 2)
          }
        </p>

        {(turn.metadata?.internal_monologue || turn.content?.internal_monologue) && (
          <div className="space-y-2">
            <button
              onClick={() => setShowInternalMonologue(!showInternalMonologue)}
              className="flex items-center gap-1 text-xs text-blue-electric hover:text-blue-electric/80"
            >
              {showInternalMonologue ? (
                <EyeSlashIcon className="w-3 h-3" />
              ) : (
                <EyeIcon className="w-3 h-3" />
              )}
              {showInternalMonologue ? 'Hide' : 'Show'} Internal Monologue
            </button>

            {showInternalMonologue && (
              <div className="bg-navy-deep/50 p-3 rounded-lg border-l-2 border-blue-electric/30">
                <div className="flex items-center gap-1 mb-1">
                  <span className="text-xs text-blue-electric opacity-75">Internal Monologue:</span>
                </div>
                <p className="text-xs text-secondary italic opacity-90">
                  {turn.metadata?.internal_monologue || turn.content?.internal_monologue}
                </p>
              </div>
            )}
          </div>
        )}
      </div>
    </div>
  );
};