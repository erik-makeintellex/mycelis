/**
 * AgentCard - Definitive card component for the Agent Library
 *
 * Prescriptive implementation following Phase 2 specifications:
 * - Background: bg-navy-medium, border, rounded-lg, p-6 padding
 * - Content arranged with space-y-4 vertical spacing
 * - "Edit" (secondary) and "Add to Team" (primary) buttons with icons
 */

import React from 'react';
import { Edit3, Plus } from 'lucide-react';

interface AgentCardProps {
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
  className?: string;
}

const getProviderLabel = (provider: string): string => {
  const providerMap: Record<string, string> = {
    'claude-3.5-sonnet': 'Claude 3.5 Sonnet',
    'claude-3-haiku': 'Claude 3 Haiku',
    'gpt-4o': 'GPT-4o',
    'gpt-4o-mini': 'GPT-4o Mini',
    'gemini-1.5-pro': 'Gemini 1.5 Pro',
    'gemini-1.5-flash': 'Gemini 1.5 Flash'
  };
  return providerMap[provider] || provider;
};

export const AgentCard: React.FC<AgentCardProps> = ({
  persona,
  onEdit,
  onAddToTeam,
  className = ''
}) => {
  return (
    <div
      className={`bg-navy-medium rounded-lg space-y-4 shadow-xl hover:shadow-2xl transition-all duration-300 ${className}`}
      style={{
        border: '2px solid rgba(59, 130, 246, 0.3)',
        borderRadius: '8px',
        padding: '0'
      }}
      onMouseEnter={(e) => {
        e.currentTarget.style.border = '2px solid rgba(59, 130, 246, 0.8)';
      }}
      onMouseLeave={(e) => {
        e.currentTarget.style.border = '2px solid rgba(59, 130, 246, 0.3)';
      }}
    >
      {/* Agent Name and Category */}
      <div style={{ margin: '24px', marginBottom: '16px' }}>
        <h3 className="text-xl font-semibold text-text-primary leading-tight" style={{ marginBottom: '12px' }}>
          {persona.name}
        </h3>
        <div style={{ display: 'flex', gap: '8px', flexWrap: 'wrap' }}>
          <p className="text-sm text-blue-electric font-medium px-2 py-1 bg-blue-electric/10 rounded-md inline-block">
            {persona.category}
          </p>
          <p className="text-sm text-purple-400 font-medium px-2 py-1 bg-purple-400/10 rounded-md inline-block">
            {getProviderLabel(persona.provider)}
          </p>
        </div>
      </div>

      {/* Description */}
      <div style={{ margin: '0 24px 16px 24px' }}>
        <p className="text-text-secondary text-sm leading-relaxed">
          {persona.description}
        </p>
      </div>

      {/* Capabilities */}
      <div style={{ margin: '0 24px 16px 24px' }}>
        <h4 className="text-sm font-medium text-text-primary" style={{ marginBottom: '12px' }}>
          Key Capabilities
        </h4>
        <ul style={{ paddingLeft: '8px' }}>
          {persona.capabilities.slice(0, 3).map((capability, index) => (
            <li key={index} className="text-sm text-text-secondary flex items-center" style={{ marginBottom: '8px' }}>
              <span className="w-1.5 h-1.5 bg-blue-electric rounded-full mr-3 flex-shrink-0"></span>
              {capability}
            </li>
          ))}
          {persona.capabilities.length > 3 && (
            <li className="text-xs text-text-tertiary italic" style={{ marginLeft: '20px' }}>
              +{persona.capabilities.length - 3} more capabilities
            </li>
          )}
        </ul>
      </div>

      {/* Tools */}
      <div style={{ margin: '0 24px 16px 24px' }}>
        <h4 className="text-sm font-medium text-text-primary" style={{ marginBottom: '12px' }}>
          Available Tools
        </h4>
        <div className="flex flex-wrap gap-2">
          {persona.tools.slice(0, 4).map((tool, index) => (
            <span
              key={index}
              className="inline-flex items-center px-3 py-1.5 rounded-md text-xs font-medium bg-blue-electric/20 text-blue-electric border border-blue-electric/30"
            >
              {tool}
            </span>
          ))}
          {persona.tools.length > 4 && (
            <span className="inline-flex items-center px-3 py-1.5 rounded-md text-xs font-medium bg-gray-600/50 text-gray-300 border border-gray-500">
              +{persona.tools.length - 4}
            </span>
          )}
        </div>
      </div>

      {/* Status */}
      <div className="border-t border-gray-600" style={{ margin: '16px 24px 16px 24px', paddingTop: '16px' }}>
        <div className="flex items-center justify-between">
          <div className="flex items-center space-x-3">
            <div className={`w-3 h-3 rounded-full ${
              persona.status === 'Active' ? 'bg-green-400' : 'bg-red-400'
            }`} />
            <span className={`text-sm font-medium ${
              persona.status === 'Active' ? 'text-green-400' : 'text-red-400'
            }`}>
              {persona.status}
            </span>
          </div>
        </div>
      </div>

      {/* Action Buttons */}
      <div className="flex space-x-3" style={{ margin: '16px 24px 24px 24px' }}>
        <button
          onClick={() => onEdit?.(persona.id)}
          className="flex items-center justify-center space-x-2 px-4 py-2.5 bg-gray-600 hover:bg-gray-500 text-white text-sm rounded-md transition-colors flex-1 border border-gray-500"
        >
          <Edit3 className="h-4 w-4" />
          <span>Edit</span>
        </button>
        <button
          onClick={() => onAddToTeam?.(persona.id)}
          className="flex items-center justify-center space-x-2 px-4 py-2.5 bg-blue-electric hover:bg-blue-electric/80 text-navy-deep text-sm rounded-md transition-colors flex-1 border border-blue-electric/50 font-medium"
        >
          <Plus className="h-4 w-4" />
          <span>Add to Team</span>
        </button>
      </div>
    </div>
  );
};