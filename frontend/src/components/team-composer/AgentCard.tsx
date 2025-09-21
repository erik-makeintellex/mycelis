/**
 * AgentCard - Reusable agent card component for Team Composer
 *
 * A distinct visual block component representing an agent persona.
 * Used in both the Agent Library panel and Selected Team panel.
 */

import React from 'react';
import { CpuChipIcon, PlusIcon, XMarkIcon, CogIcon } from '@heroicons/react/24/outline';
import { Button } from '../ui/Button';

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
    <div
      className="bg-navy-medium rounded-lg shadow-lg hover:shadow-xl transition-all duration-300"
      style={{
        border: '2px solid rgba(59, 130, 246, 0.3)',
        borderRadius: '8px',
        padding: '20px',
        marginBottom: '16px'
      }}
      onMouseEnter={(e) => {
        e.currentTarget.style.border = '2px solid rgba(59, 130, 246, 0.8)';
      }}
      onMouseLeave={(e) => {
        e.currentTarget.style.border = '2px solid rgba(59, 130, 246, 0.3)';
      }}
    >
      <div className="flex items-start justify-between">
        <div className="flex items-start space-x-4 flex-1">
          <div className="p-2 bg-blue-electric/20 rounded-lg border border-blue-electric/30 flex-shrink-0">
            <CpuChipIcon className="w-5 h-5 text-blue-electric" />
          </div>
          <div className="flex-1 min-w-0">
            <h4 className="text-text-primary font-semibold text-base leading-tight" style={{ marginBottom: '8px' }}>
              {agent.name}
            </h4>
            <div className="bg-navy-light/15 rounded-lg p-3 border border-gray-600/15">
              <p className="text-text-secondary text-sm leading-relaxed line-clamp-2">
                {agent.description}
              </p>
            </div>
            <div className="mt-3">
              <span className="text-xs text-blue-electric font-medium px-2 py-1 bg-blue-electric/10 rounded-md border border-blue-electric/20">
                {agent.category}
              </span>
            </div>
          </div>
        </div>

        <div className="flex items-start space-x-2 ml-4">
          {variant === 'library' && onAddToTeam && (
            <Button
              onClick={() => onAddToTeam(agent)}
              variant="primary"
              size="sm"
              style={{ minWidth: '120px' }}
            >
              <PlusIcon className="w-4 h-4 mr-2" />
              Add to Team
            </Button>
          )}

          {variant === 'team' && (
            <>
              {onConfigure && (
                <Button
                  onClick={() => onConfigure(agent.persona_id)}
                  variant="secondary"
                  size="sm"
                  style={{ padding: '0 12px', minWidth: '44px' }}
                >
                  <CogIcon className="w-4 h-4" />
                </Button>
              )}
              {onRemoveFromTeam && (
                <Button
                  onClick={() => onRemoveFromTeam(agent.persona_id)}
                  variant="danger"
                  size="sm"
                  style={{ padding: '0 12px', minWidth: '44px' }}
                >
                  <XMarkIcon className="w-4 h-4" />
                </Button>
              )}
            </>
          )}
        </div>
      </div>
    </div>
  );
};