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
  };
  onEdit?: (id: string) => void;
  onAddToTeam?: (id: string) => void;
  className?: string;
}

export const AgentCard: React.FC<AgentCardProps> = ({
  persona,
  onEdit,
  onAddToTeam,
  className = ''
}) => {
  return (
    <div className={`bg-navy-medium border-2 border-gray-600 rounded-lg p-8 space-y-5 shadow-lg hover:border-blue-electric/50 transition-colors ${className}`}>
      {/* Agent Name and Category */}
      <div className="space-y-3">
        <h3 className="text-xl font-semibold text-text-primary leading-tight">
          {persona.name}
        </h3>
        <p className="text-sm text-blue-electric font-medium px-2 py-1 bg-blue-electric/10 rounded-md inline-block">
          {persona.category}
        </p>
      </div>

      {/* Description */}
      <div className="px-2">
        <p className="text-text-secondary text-sm leading-relaxed">
          {persona.description}
        </p>
      </div>

      {/* Capabilities */}
      <div className="px-2">
        <h4 className="text-sm font-medium text-text-primary mb-3">
          Key Capabilities
        </h4>
        <ul className="space-y-2 ml-2">
          {persona.capabilities.slice(0, 3).map((capability, index) => (
            <li key={index} className="text-sm text-text-secondary flex items-center">
              <span className="w-1.5 h-1.5 bg-blue-electric rounded-full mr-3 flex-shrink-0"></span>
              {capability}
            </li>
          ))}
          {persona.capabilities.length > 3 && (
            <li className="text-xs text-text-tertiary italic ml-5">
              +{persona.capabilities.length - 3} more capabilities
            </li>
          )}
        </ul>
      </div>

      {/* Tools */}
      <div className="px-2">
        <h4 className="text-sm font-medium text-text-primary mb-3">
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
      <div className="pt-4 border-t border-gray-600 px-2">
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
      <div className="flex space-x-3 pt-3 px-2">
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