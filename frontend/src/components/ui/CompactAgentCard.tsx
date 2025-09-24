/**
 * CompactAgentCard - Ultra-compact agent card with expand/collapse functionality
 *
 * Design Goals:
 * - Compact view: 320px width, 80px height (vs current 600px+ width, 400px+ height)
 * - Information density: 4-6 cards per row instead of 1-2
 * - Click to expand: Reveal full details in-place
 * - Shared state provider keeps cards coordinated across the library
 */

import React, { useState, useContext } from 'react';
import { ChevronDown, ChevronUp, Cpu, Edit3 } from 'lucide-react';

// Shared provider coordinates card expansion and selection across the application
interface AgentCardContext {
  expandedCard: string | null;
  setExpandedCard: (cardId: string | null) => void;
  selectedAgents: Set<string>;
  toggleAgentSelection: (agentId: string) => void;
  clearSelection: () => void;
}

const AgentCardContext = React.createContext<AgentCardContext>({
  expandedCard: null,
  setExpandedCard: () => {},
  selectedAgents: new Set(),
  toggleAgentSelection: () => {},
  clearSelection: () => {}
});

export const useAgentCardContext = () => useContext(AgentCardContext);

export const AgentCardProvider: React.FC<{ children: React.ReactNode }> = ({ children }) => {
  const [expandedCard, setExpandedCard] = useState<string | null>(null);
  const [selectedAgents, setSelectedAgents] = useState<Set<string>>(new Set());

  const toggleAgentSelection = (agentId: string) => {
    setSelectedAgents(prev => {
      const newSet = new Set(prev);
      if (newSet.has(agentId)) {
        newSet.delete(agentId);
      } else {
        newSet.add(agentId);
      }
      return newSet;
    });
  };

  const clearSelection = () => {
    setSelectedAgents(new Set());
  };

  return (
    <AgentCardContext.Provider value={{
      expandedCard,
      setExpandedCard,
      selectedAgents,
      toggleAgentSelection,
      clearSelection
    }}>
      {children}
    </AgentCardContext.Provider>
  );
};

interface CompactAgentCardProps {
  persona: {
    id: string;
    name: string;
    category: string;
    description: string;
    capabilities: string[];
    tools: string[];
    status: string;
    lastUpdated: string;
    provider: string;
    backend_connection_id: string;
  };
  onEdit?: (id: string) => void;
  onAddToTeam?: (id: string) => void;
  onRemoveFromTeam?: (id: string) => void;
  variant?: 'library' | 'team' | 'selected';
  className?: string;
}

const getProviderLabel = (provider: string): string => {
  const providerMap: Record<string, string> = {
    ollama: 'Ollama (Local)',
    'lm-studio': 'LM Studio',
    vllm: 'vLLM',
    'claude-3.5-sonnet': 'Claude 3.5',
    'claude-3-haiku': 'Claude 3',
    'gpt-4o': 'GPT-4o',
    'gpt-4o-mini': 'GPT-4o Mini',
    'gemini-1.5-pro': 'Gemini 1.5 Pro',
    'gemini-1.5-flash': 'Gemini 1.5'
  };
  return providerMap[provider] || provider;
};

export const CompactAgentCard: React.FC<CompactAgentCardProps> = ({
  persona,
  onEdit,
  onAddToTeam,
  onRemoveFromTeam,
  variant = 'library',
  className = ''
}) => {
  const { expandedCard, setExpandedCard, selectedAgents, toggleAgentSelection } = useAgentCardContext();
  const isExpanded = expandedCard === persona.id;
  const isSelected = variant === 'selected' || selectedAgents.has(persona.id);

  const handleCardClick = () => {
    setExpandedCard(isExpanded ? null : persona.id);
  };

  const handleAssignClick = (event: React.MouseEvent) => {
    event.stopPropagation();
    toggleAgentSelection(persona.id);
    if (variant === 'selected') {
      onRemoveFromTeam?.(persona.id);
    } else {
      onAddToTeam?.(persona.id);
    }
  };

  return (
    <div
      className={`bg-navy-medium rounded-lg transition-all duration-300 cursor-pointer ${
        isExpanded ? 'shadow-2xl' : 'shadow-lg hover:shadow-xl'
      } ${isSelected ? 'ring-2 ring-blue-electric' : ''} ${className}`}
      style={{
        border: `2px solid ${isSelected ? 'rgba(59, 130, 246, 0.8)' : 'rgba(59, 130, 246, 0.3)'}`,
        borderRadius: '8px',
        width: '100%',
        minHeight: isExpanded ? '360px' : '140px',
        maxHeight: isExpanded ? 'none' : '140px',
        overflow: 'hidden',
        marginBottom: '12px',
        display: 'flex',
        flexDirection: 'column',
        boxSizing: 'border-box'
      }}
      onClick={handleCardClick}
      onMouseEnter={(e) => {
        if (!isSelected) {
          e.currentTarget.style.border = '2px solid rgba(59, 130, 246, 0.6)';
        }
      }}
      onMouseLeave={(e) => {
        if (!isSelected) {
          e.currentTarget.style.border = '2px solid rgba(59, 130, 246, 0.3)';
        }
      }}
    >
      {/* Compact View (Always Visible) */}
      <div style={{
        padding: '20px 24px',
        display: 'flex',
        flexDirection: 'row',
        gap: '20px',
        height: '100%',
        alignItems: 'center'
      }}>
        {/* Left Section - Icon and Basic Info */}
        <div style={{ display: 'flex', alignItems: 'center', gap: '12px', flex: '1', minWidth: '0' }}>
          {/* Icon */}
          <div className="p-2 bg-blue-electric/20 rounded-lg border border-blue-electric/30 flex-shrink-0">
            <Cpu className="w-4 h-4 text-blue-electric" />
          </div>

          {/* Agent Information */}
          <div className="flex-1 min-w-0">
            {/* Agent Name Row with Status Icon */}
            <div className="mb-2">
              <span className="text-text-primary font-semibold text-base leading-tight">
                {persona.name}
              </span>
              <span className={`inline-block w-2 h-2 rounded-full ml-2 ${
                persona.status === 'Active' ? 'bg-green-400' : 'bg-red-400'
              }`} />
            </div>

            {/* Category Only */}
            <div>
              <span className="text-xs text-blue-electric font-medium bg-blue-electric/10 px-2 py-0.5 rounded">
                {persona.category}
              </span>
            </div>
          </div>
        </div>

        {/* Provider Text - Far Right */}
        <div style={{ display: 'flex', alignItems: 'center', flexShrink: 0, marginRight: '12px' }}>
          <span className="text-xs text-purple-400 font-medium">
            {getProviderLabel(persona.provider)}
          </span>
        </div>


        {/* Right Section - Actions and Controls */}
        <div style={{ display: 'flex', alignItems: 'center', gap: '12px', flexShrink: 0 }}>
          {/* Expand/Collapse Icon */}
          <div className="flex-shrink-0">
            {isExpanded ? (
              <ChevronUp className="w-4 h-4 text-gray-400" />
            ) : (
              <ChevronDown className="w-4 h-4 text-gray-400" />
            )}
          </div>
        </div>
      </div>

      {/* Expanded View (Conditional) */}
      {isExpanded && (
        <div style={{
          padding: '0 24px 24px 24px',
          borderTop: '1px solid rgba(100, 116, 139, 0.2)',
          width: '100%',
          boxSizing: 'border-box'
        }}>
          {/* Description */}
          <div style={{ marginTop: '16px', marginBottom: '16px' }}>
            <span className="text-xs text-text-tertiary font-medium uppercase tracking-wider block mb-3">
              Description
            </span>
            <div className="bg-navy-light/20 rounded p-4 border border-gray-600/20" style={{
              width: '100%',
              boxSizing: 'border-box'
            }}>
              <p className="text-text-secondary text-sm leading-relaxed" style={{
                wordWrap: 'break-word',
                whiteSpace: 'normal',
                margin: '0',
                padding: '0',
                width: '100%',
                maxWidth: '100%',
                overflow: 'hidden',
                textOverflow: 'ellipsis',
                display: 'block'
              }}>
                {persona.description}
              </p>
            </div>
          </div>

          {/* Capabilities */}
          <div style={{ marginBottom: '16px' }}>
            <span className="text-xs text-text-tertiary font-medium uppercase tracking-wider block mb-3">
              Key Capabilities
            </span>
            <div className="bg-navy-light/20 rounded p-4 border border-gray-600/20">
              <ul style={{ paddingLeft: '0', margin: '0' }}>
                {persona.capabilities.slice(0, 4).map((capability, index) => (
                  <li key={index} className="text-sm text-text-secondary flex items-start mb-3 last:mb-0">
                    <span className="w-1.5 h-1.5 bg-blue-electric rounded-full mr-3 flex-shrink-0 mt-1.5"></span>
                    <span className="leading-relaxed break-words overflow-hidden">{capability}</span>
                  </li>
                ))}
                {persona.capabilities.length > 4 && (
                  <li className="text-xs text-text-tertiary italic mt-3">
                    +{persona.capabilities.length - 4} more capabilities
                  </li>
                )}
              </ul>
            </div>
          </div>


          {/* Expanded Actions */}
         {variant === 'library' && onEdit && (
            <div style={{
              display: 'flex',
              gap: '12px',
              paddingTop: '16px',
              borderTop: '1px solid rgba(100, 116, 139, 0.2)',
              position: 'relative',
              zIndex: 10
            }}>
              <button
                onClick={(e) => {
                  e.stopPropagation();
                  e.preventDefault();
                  console.log('Edit button clicked for agent:', persona.id);
                  if (onEdit) {
                    onEdit(persona.id);
                  }
                }}
                style={{
                  padding: '10px 16px',
                  fontSize: '13px',
                  fontWeight: '600',
                  cursor: 'pointer',
                  backgroundColor: '#374151',
                  color: 'white',
                  border: '1px solid #6B7280',
                  borderRadius: '6px',
                  display: 'flex',
                  alignItems: 'center',
                  gap: '8px',
                  transition: 'all 0.2s',
                  position: 'relative',
                  zIndex: 30
                }}
                onMouseOver={(e) => {
                  e.currentTarget.style.backgroundColor = '#4B5563';
                }}
                onMouseOut={(e) => {
                  e.currentTarget.style.backgroundColor = '#374151';
                }}
              >
                <Edit3 className="w-4 h-4" />
                Edit Configuration
              </button>
            </div>
          )}

          <div style={{ marginTop: '16px', display: 'flex', justifyContent: 'flex-end' }}>
            <button
              onClick={handleAssignClick}
              disabled={!onAddToTeam && !onRemoveFromTeam}
              style={{
                padding: '8px 14px',
                borderRadius: '6px',
                fontSize: '13px',
                fontWeight: 600,
                border: '1px solid rgba(59, 130, 246, 0.3)',
                backgroundColor: variant === 'selected' ? 'rgba(220, 38, 38, 0.1)' : 'rgba(59, 130, 246, 0.2)',
                color: variant === 'selected' ? '#FCA5A5' : '#60A5FA',
                cursor: onAddToTeam || onRemoveFromTeam ? 'pointer' : 'not-allowed'
              }}
            >
              {variant === 'selected' ? 'Remove from Team' : 'Add to Team'}
            </button>
          </div>
        </div>
      )}
    </div>
  );
};
