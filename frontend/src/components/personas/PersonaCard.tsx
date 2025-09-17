/**
 * Individual persona card component for displaying agent persona details in grid view.
 *
 * Presents key persona information including name, type, description, tools,
 * and system prompt structure in a compact, interactive card format. Supports
 * click-to-select functionality for detailed view and visual indicators for
 * persona status and capabilities.
 *
 * @param persona - Agent persona data to display
 * @param onSelect - Callback when card is clicked for detailed view
 * @returns {JSX.Element} Interactive persona card with complete details
 */

import React from 'react';
import {
  CpuChipIcon,
  CheckCircleIcon,
  ClockIcon
} from '@heroicons/react/24/outline';
import { type AgentPersona } from '../../services/agentPersonas';

interface PersonaCardProps {
  persona: AgentPersona;
  onSelect: (persona: AgentPersona) => void;
}

export const PersonaCard: React.FC<PersonaCardProps> = ({ persona, onSelect }) => {
  const getToolIcon = (toolName: string): string => {
    switch (toolName) {
      case 'web_search':
        return '🔍';
      case 'write_text_file':
        return '📝';
      default:
        return '🔧';
    }
  };

  const getPersonaTypeInfo = (tools: string[]) => {
    if (tools.includes('web_search')) {
      return { type: 'Research Agent', color: 'text-blue-400', bgColor: 'bg-blue-400/20' };
    }
    if (tools.includes('write_text_file')) {
      return { type: 'Content Agent', color: 'text-green-400', bgColor: 'bg-green-400/20' };
    }
    return { type: 'General Agent', color: 'text-purple-400', bgColor: 'bg-purple-400/20' };
  };

  const formatDate = (dateString: string | null | undefined): string => {
    if (!dateString) {
      return 'Unknown';
    }

    try {
      const date = new Date(dateString);
      if (isNaN(date.getTime())) {
        return 'Invalid date';
      }
      return date.toLocaleDateString();
    } catch (error) {
      console.warn('Failed to format date:', dateString, error);
      return 'Invalid date';
    }
  };

  const typeInfo = getPersonaTypeInfo(persona.allowed_tools);

  return (
    <div
      className="card hover:border-blue-electric/30 transition-all duration-200 cursor-pointer"
      onClick={() => onSelect(persona)}
    >
      {/* Header */}
      <div className="flex items-start gap-3 mb-4">
        <div className={`w-12 h-12 rounded-xl ${typeInfo.bgColor} flex items-center justify-center`}>
          <CpuChipIcon className={`w-6 h-6 ${typeInfo.color}`} />
        </div>
        <div className="flex-1 min-w-0">
          <h3 className="font-semibold text-primary truncate">{persona.name}</h3>
          <p className={`text-sm ${typeInfo.color}`}>{typeInfo.type}</p>
        </div>
        {persona.is_active && (
          <div className="w-3 h-3 bg-green-400 rounded-full animate-pulse" />
        )}
      </div>

      {/* Description */}
      <p className="text-sm text-secondary mb-4 line-clamp-2">
        {persona.description || "No description available"}
      </p>

      {/* Tools */}
      <div className="mb-4">
        <h4 className="text-xs font-medium text-primary mb-2">AVAILABLE TOOLS</h4>
        <div className="flex flex-wrap gap-2">
          {persona.allowed_tools.map((tool) => (
            <span
              key={tool}
              className="inline-flex items-center gap-1 px-2 py-1 bg-navy-medium/50 rounded-full text-xs text-secondary"
            >
              <span>{getToolIcon(tool)}</span>
              {tool}
            </span>
          ))}
        </div>
      </div>

      {/* System Prompt Preview */}
      <div className="mb-4">
        <h4 className="text-xs font-medium text-primary mb-2">PROMPT STRUCTURE</h4>
        <div className="bg-navy-deep/50 rounded p-2">
          <code className="text-xs text-secondary font-mono">
            {persona.system_prompt.includes('<instructions>')
              ? '✓ XML-structured prompt'
              : 'Plain text prompt'
            }
          </code>
        </div>
      </div>

      {/* Footer */}
      <div className="flex items-center justify-between text-xs text-secondary pt-4 border-t border-navy-medium/30">
        <span>Updated {formatDate(persona.updated_at)}</span>
        <div className="flex items-center gap-1">
          {persona.is_active ? (
            <CheckCircleIcon className="w-4 h-4 text-green-400" />
          ) : (
            <ClockIcon className="w-4 h-4 text-secondary" />
          )}
          <span>{persona.is_active ? 'Active' : 'Inactive'}</span>
        </div>
      </div>
    </div>
  );
};