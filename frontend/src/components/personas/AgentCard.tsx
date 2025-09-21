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
import { Button } from '../ui/Button';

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
      <div style={{ margin: '28px', marginBottom: '32px' }}>
        <h3 className="text-2xl font-bold text-text-primary leading-tight" style={{ marginBottom: '24px' }}>
          {persona.name}
        </h3>
        <div className="bg-navy-light/25 rounded-lg p-4 border border-gray-600/25">
          <div className="flex items-center justify-between">
            <div>
              <span className="text-xs text-text-tertiary font-medium uppercase tracking-wider block mb-2">Agent Category</span>
              <span className="text-base text-blue-electric font-semibold">
                {persona.category}
              </span>
            </div>
            <div className="text-right">
              <span className="text-xs text-text-tertiary font-medium uppercase tracking-wider block mb-2">AI Provider</span>
              <span className="text-base text-purple-400 font-semibold">
                {getProviderLabel(persona.provider)}
              </span>
            </div>
          </div>
        </div>
      </div>

      {/* Description */}
      <div style={{ margin: '0 28px 32px 28px' }}>
        <span className="text-xs text-text-tertiary font-medium uppercase tracking-wider block mb-4">Agent Description</span>
        <div className="bg-navy-light/20 rounded-lg p-5 border border-gray-600/20">
          <p className="text-text-secondary text-base leading-relaxed max-w-none">
            {persona.description}
          </p>
        </div>
      </div>

      {/* Capabilities */}
      <div style={{ margin: '0 24px 24px 24px' }}>
        <h4 className="text-sm font-medium text-text-primary" style={{ marginBottom: '18px' }}>
          Key Capabilities
        </h4>
        <div className="bg-navy-light/20 rounded-lg p-5 border border-gray-600/20">
          <ul style={{ paddingLeft: '0' }}>
            {persona.capabilities.slice(0, 3).map((capability, index) => (
              <li key={index} className="text-sm text-text-secondary flex items-start" style={{ marginBottom: '14px' }}>
                <span className="w-2 h-2 bg-blue-electric rounded-full mr-3 flex-shrink-0" style={{ marginTop: '6px' }}></span>
                <span className="leading-relaxed">{capability}</span>
              </li>
            ))}
            {persona.capabilities.length > 3 && (
              <li className="text-xs text-text-tertiary italic flex items-start" style={{ marginTop: '8px' }}>
                <span className="w-2 h-2 bg-gray-500 rounded-full mr-3 flex-shrink-0" style={{ marginTop: '4px' }}></span>
                <span>+{persona.capabilities.length - 3} more capabilities</span>
              </li>
            )}
          </ul>
        </div>
      </div>

      {/* Tools */}
      <div style={{ margin: '0 24px 24px 24px' }}>
        <h4 className="text-sm font-medium text-text-primary" style={{ marginBottom: '18px' }}>
          Available Tools
        </h4>
        <div className="bg-navy-light/20 rounded-lg p-5 border border-gray-600/20">
          <div className="flex flex-wrap gap-3">
            {persona.tools.slice(0, 4).map((tool, index) => (
              <span
                key={index}
                className="inline-flex items-center px-3 py-2 rounded-md text-xs font-medium bg-blue-electric/20 text-blue-electric border border-blue-electric/30 hover:bg-blue-electric/30 transition-colors"
              >
                {tool}
              </span>
            ))}
            {persona.tools.length > 4 && (
              <span className="inline-flex items-center px-3 py-2 rounded-md text-xs font-medium bg-gray-600/50 text-gray-300 border border-gray-500">
                +{persona.tools.length - 4}
              </span>
            )}
          </div>
        </div>
      </div>

      {/* Status */}
      <div className="border-t border-gray-600" style={{ margin: '20px 24px 20px 24px', paddingTop: '20px' }}>
        <div className="bg-navy-light/15 rounded-lg p-4 border border-gray-600/15">
          <div className="flex items-center space-x-3">
            <div className={`w-3 h-3 rounded-full ${
              persona.status === 'Active' ? 'bg-green-400' : 'bg-red-400'
            }`} />
            <span className="text-text-tertiary text-sm font-medium">Status:</span>
            <span className={`text-sm font-medium ${
              persona.status === 'Active' ? 'text-green-400' : 'text-red-400'
            }`}>
              {persona.status}
            </span>
          </div>
        </div>
      </div>

      {/* Action Buttons */}
      <div style={{ margin: '16px 24px 24px 24px' }}>
        <div style={{ display: 'flex', gap: '16px', alignItems: 'center' }}>
          <Button
            onClick={() => onEdit?.(persona.id)}
            variant="secondary"
            size="sm"
            style={{ flex: '1', minWidth: '100px' }}
          >
            <Edit3 className="h-4 w-4 mr-2" />
            Edit
          </Button>
          <Button
            onClick={() => onAddToTeam?.(persona.id)}
            variant="primary"
            size="sm"
            style={{ flex: '1', minWidth: '120px' }}
          >
            <Plus className="h-4 w-4 mr-2" />
            Add to Team
          </Button>
        </div>
      </div>
    </div>
  );
};