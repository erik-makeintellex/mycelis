/**
 * AgentCard - Reusable agent card component for Team Composer
 *
 * A distinct visual block component representing an agent persona.
 * Used in both the Agent Library panel and Selected Team panel.
 */

import React from 'react';
import { CpuChipIcon, PlusIcon, XMarkIcon, CogIcon } from '@heroicons/react/24/outline';

export interface AgentCardData {
  persona_id: string;
  name: string;
  description: string;
  category: string;
  allowed_tools: string[];
  is_active: boolean;
}

interface AgentCardProps {
  agent: AgentCardData;
  variant: 'library' | 'team';
  onAddToTeam?: (agent: AgentCardData) => void;
  onRemoveFromTeam?: (personaId: string) => void;
  onConfigure?: (personaId: string) => void;
}

export const AgentCard: React.FC<AgentCardProps> = ({
  agent,
  variant,
  onAddToTeam,
  onRemoveFromTeam,
  onConfigure
}) => {
  return (
    <div className="bg-navy-medium p-4 rounded-lg mb-4">
      <div className="flex items-start justify-between">
        <div className="flex items-start space-x-3 flex-1">
          <CpuChipIcon className="w-5 h-5 text-blue-electric mt-0.5 flex-shrink-0" />
          <div className="flex-1 min-w-0">
            <h4 className="text-white font-medium text-sm">{agent.name}</h4>
            <p className="text-gray-400 text-xs mt-1 line-clamp-2">{agent.description}</p>
          </div>
        </div>

        <div className="flex items-center space-x-2 ml-3">
          {variant === 'library' && onAddToTeam && (
            <button
              onClick={() => onAddToTeam(agent)}
              className="bg-blue-electric hover:bg-blue-electric/80 text-white px-3 py-1 rounded text-xs font-medium flex items-center space-x-1"
            >
              <PlusIcon className="w-3 h-3" />
              <span>Add to Team</span>
            </button>
          )}

          {variant === 'team' && (
            <>
              {onConfigure && (
                <button
                  onClick={() => onConfigure(agent.persona_id)}
                  className="text-gray-400 hover:text-white p-1"
                >
                  <CogIcon className="w-4 h-4" />
                </button>
              )}
              {onRemoveFromTeam && (
                <button
                  onClick={() => onRemoveFromTeam(agent.persona_id)}
                  className="text-red-400 hover:text-red-300 p-1"
                >
                  <XMarkIcon className="w-4 h-4" />
                </button>
              )}
            </>
          )}
        </div>
      </div>
    </div>
  );
};