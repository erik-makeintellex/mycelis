/**
 * PersonaCard - The foundational visual building block for the Agent Library.
 *
 * A single, reusable component that renders an agent persona with standardized
 * styling and fixed dimensions for consistent grid layout. Built for Phase V.1
 * Agent Library & Team Composer system.
 */

import React from 'react';
import { Cpu, Edit3, CheckCircle, XCircle } from 'lucide-react';

export interface PersonaCardData {
  persona_id: string;
  name: string;
  description: string;
  category?: string;
  allowed_tools: string[];
  is_active: boolean;
  default_provider: string;
  default_model: string;
}

interface PersonaCardProps {
  persona: PersonaCardData;
  variant?: 'library' | 'team-composer';
  onEdit?: (personaId: string) => void;
  onAddToTeam?: (persona: PersonaCardData) => void;
  showAddButton?: boolean;
}

export const PersonaCard: React.FC<PersonaCardProps> = ({
  persona,
  variant = 'library',
  onEdit,
  onAddToTeam,
  showAddButton = false
}) => {
  const getCategoryColor = (category?: string) => {
    switch (category?.toLowerCase()) {
      case 'research': return 'text-blue-400';
      case 'content': return 'text-green-400';
      case 'financial': return 'text-yellow-400';
      case 'analysis': return 'text-purple-400';
      case 'creative': return 'text-pink-400';
      case 'technical': return 'text-orange-400';
      default: return 'text-gray-400';
    }
  };

  return (
    <div className="bg-navy-medium border border-gray-700 rounded-lg p-4 flex flex-col h-64">
      {/* Header */}
      <div className="flex items-center space-x-4 mb-4">
        <Cpu className="h-8 w-8 text-blue-electric" />
        <div className="flex-1 min-w-0">
          <h3 className="text-white font-semibold text-lg truncate">
            {persona.name}
          </h3>
          {persona.category && (
            <p className={`text-sm ${getCategoryColor(persona.category)}`}>
              {persona.category}
            </p>
          )}
        </div>
      </div>

      {/* Body */}
      <div className="flex-grow">
        <p className="text-gray-300 text-sm mb-4 line-clamp-3">
          {persona.description}
        </p>

        {/* Available Tools Section */}
        <div className="mb-4">
          <h4 className="text-white text-sm font-medium mb-2">Available Tools</h4>
          <div className="flex flex-wrap gap-1">
            {persona.allowed_tools.slice(0, 3).map((tool, index) => (
              <span
                key={index}
                className="inline-flex items-center px-2 py-1 rounded-md text-xs font-medium bg-blue-electric/20 text-blue-electric"
              >
                {tool}
              </span>
            ))}
            {persona.allowed_tools.length > 3 && (
              <span className="inline-flex items-center px-2 py-1 rounded-md text-xs font-medium bg-gray-600 text-gray-300">
                +{persona.allowed_tools.length - 3}
              </span>
            )}
          </div>
        </div>
      </div>

      {/* Footer */}
      <div className="mt-auto pt-4 border-t border-gray-700">
        <div className="flex items-center justify-between">
          {/* Status Badge */}
          <div className="flex items-center space-x-2">
            {persona.is_active ? (
              <div className="flex items-center space-x-1">
                <CheckCircle className="h-4 w-4 text-green-400" />
                <span className="text-green-400 text-sm font-medium">Active</span>
              </div>
            ) : (
              <div className="flex items-center space-x-1">
                <XCircle className="h-4 w-4 text-red-400" />
                <span className="text-red-400 text-sm font-medium">Inactive</span>
              </div>
            )}
          </div>

          {/* Action Button */}
          {variant === 'library' && (
            <button
              onClick={() => onEdit?.(persona.persona_id)}
              className="flex items-center space-x-1 px-3 py-1 bg-gray-600 hover:bg-gray-500 text-white text-sm rounded-md transition-colors"
            >
              <Edit3 className="h-3 w-3" />
              <span>Edit</span>
            </button>
          )}

          {variant === 'team-composer' && showAddButton && (
            <button
              onClick={() => onAddToTeam?.(persona)}
              className="px-3 py-1 bg-blue-electric hover:bg-blue-electric/80 text-white text-sm rounded-md transition-colors"
            >
              Add to Team
            </button>
          )}
        </div>
      </div>
    </div>
  );
};