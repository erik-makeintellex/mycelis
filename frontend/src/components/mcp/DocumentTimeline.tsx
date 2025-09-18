/**
 * Document timeline component for displaying MCP conversation turns.
 *
 * Renders the chronological timeline of conversation turns with step indicators,
 * visual connectors, and proper turn rendering. Handles empty states and
 * provides scrollable view for long conversations.
 *
 * @param document - MCP document with turns to display
 * @returns {JSX.Element} Timeline view of conversation turns
 */

import React from 'react';
import { DocumentTextIcon } from '@heroicons/react/24/outline';
import { MockMcpDocument } from '../../pages/AgentValidation';
import { TurnRenderer } from './TurnRenderer';

interface DocumentTimelineProps {
  document: MockMcpDocument;
}

export const DocumentTimeline: React.FC<DocumentTimelineProps> = ({ document }) => {
  return (
    <div className="space-y-4 max-h-[400px] overflow-y-auto">
      {document.turns.length === 0 ? (
        <div className="text-center py-8">
          <DocumentTextIcon className="w-6 h-6 text-secondary mx-auto mb-2" style={{ width: '24px', height: '24px', minWidth: '24px', minHeight: '24px' }} />
          <p className="text-secondary text-sm">No conversation turns available</p>
        </div>
      ) : (
        document.turns.map((turn, index) => (
          <div key={turn.id} className="relative">
            {/* Step indicator */}
            <div className="mb-2 flex items-center gap-2">
              <span className="text-xs font-medium text-blue-electric bg-blue-electric/10 px-2 py-1 rounded-full">
                Turn {index + 1}
              </span>
              <span className="text-xs text-secondary">
                {turn.role.replace('_', ' ')}
              </span>
            </div>

            {/* Turn content */}
            <TurnRenderer turn={turn} />

            {/* Timeline connector */}
            {index < document.turns.length - 1 && (
              <div
                className="absolute left-4 w-px h-4 bg-gradient-to-b from-blue-electric/30 to-transparent"
                style={{ top: '100%' }}
              />
            )}
          </div>
        ))
      )}
    </div>
  );
};