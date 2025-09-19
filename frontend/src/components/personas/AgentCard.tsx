/**
 * AgentCard - Visually rich card component for grid display in the Agent Library
 * Displays agent information in a scannable, informative format
 */

import { cn } from '../../utils/cn';
import { ButtonGroup } from '../ui/ButtonGroup';
import { ToolBadge } from '../ui/ToolBadge';
import {
  Search,
  FileText,
  Users,
  User,
  Circle
} from 'lucide-react';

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

const getCategoryIcon = (category: string) => {
  switch (category) {
    case 'Research':
      return Search;
    case 'Content':
      return FileText;
    case 'Analysis':
      return Search;
    case 'Orchestration':
      return Users;
    case 'Custom':
      return User;
    default:
      return Circle;
  }
};

const getCategoryColor = (category: string) => {
  switch (category) {
    case 'Research':
      return 'text-blue-400';
    case 'Content':
      return 'text-green-400';
    case 'Analysis':
      return 'text-purple-400';
    case 'Orchestration':
      return 'text-orange-400';
    case 'Custom':
      return 'text-cyan-400';
    default:
      return 'text-gray-400';
  }
};

export const AgentCard = ({ persona, onEdit, onAddToTeam, className }: AgentCardProps) => {
  const IconComponent = getCategoryIcon(persona.category);
  const iconColor = getCategoryColor(persona.category);

  // Show top 3 capabilities for card display
  const displayCapabilities = persona.capabilities.slice(0, 3);

  // Show up to 4 tools, then indicate if there are more
  const displayTools = persona.tools.slice(0, 4);
  const remainingToolsCount = persona.tools.length - 4;

  return (
    <div className={cn(
      "bg-gradient-card border-2 border-grey-700/80 rounded-2xl p-8 transition-all duration-300 group h-full flex flex-col relative overflow-hidden backdrop-blur-sm shadow-xl shadow-grey-900/20",
      "hover:shadow-electric-lg hover:border-blue-electric/60 hover:scale-[1.02] hover:-translate-y-1 hover:shadow-2xl hover:shadow-blue-electric/10",
      className
    )}>
      {/* Background gradient overlay */}
      <div className="absolute inset-0 bg-gradient-to-br from-transparent via-transparent to-blue-electric/8 opacity-0 group-hover:opacity-100 transition-all duration-500 ease-out"></div>

      {/* Header: Name + Category Icon with Enhanced Typography */}
      <div className="flex items-start justify-between mb-6 relative z-10">
        <div className="flex-1 min-w-0">
          <h3 className="text-xl font-bold text-text-primary group-hover:text-white transition-colors duration-300 tracking-tight leading-tight mb-4">
            {persona.name}
          </h3>
          <div className="flex items-center">
            <div className={cn("p-3 rounded-xl mr-4 transition-all duration-300",
              "bg-grey-800/60 group-hover:bg-blue-electric/25 border border-grey-700/40 group-hover:border-blue-electric/30"
            )}>
              <IconComponent className={cn("h-5 w-5 transition-colors duration-300", iconColor, "group-hover:text-blue-electric")} />
            </div>
            <span className="text-base text-text-secondary font-medium group-hover:text-text-primary transition-colors duration-300 tracking-wide">{persona.category}</span>
          </div>
        </div>
        <div className="flex flex-col items-end gap-3">
          <div className={cn(
            "h-3.5 w-3.5 rounded-full transition-all duration-300 shadow-lg",
            persona.status === 'Active'
              ? 'bg-success shadow-success/40 group-hover:shadow-success/60 animate-pulse'
              : 'bg-grey-500 shadow-grey-500/40'
          )} />
          <span className="text-sm text-text-tertiary font-medium group-hover:text-text-secondary transition-colors duration-300">{persona.status}</span>
        </div>
      </div>

      {/* Enhanced Description with Better Typography */}
      <p className="text-text-secondary/90 text-base leading-relaxed mb-8 flex-grow group-hover:text-text-secondary transition-colors duration-300 font-normal">
        {persona.description}
      </p>

      {/* Enhanced Capabilities List with Professional Spacing */}
      <div className="mb-8">
        <h4 className="text-sm font-bold text-text-primary mb-4 uppercase tracking-wider group-hover:text-white transition-colors duration-300 flex items-center">
          <div className="w-2.5 h-2.5 rounded-full bg-info mr-3 group-hover:bg-white transition-colors duration-300 shadow-sm"></div>
          Key Capabilities
        </h4>
        <div className="bg-gradient-to-r from-grey-800/30 to-grey-700/20 rounded-xl p-5 border border-grey-700/30 group-hover:border-blue-electric/25 transition-all duration-300 backdrop-blur-sm">
          <ul className="space-y-3">
            {displayCapabilities.map((capability, index) => (
              <li key={index} className="text-sm text-text-secondary flex items-start group-hover:text-text-primary transition-colors duration-300">
                <span className="text-info mr-4 mt-0.5 group-hover:text-blue-electric transition-colors duration-300 font-bold">•</span>
                <span className="leading-relaxed font-medium tracking-wide">{capability}</span>
              </li>
            ))}
            {persona.capabilities.length > 3 && (
              <li className="text-sm text-text-tertiary italic font-medium pt-2 border-t border-grey-700/20 mt-4">
                +{persona.capabilities.length - 3} additional capabilities
              </li>
            )}
          </ul>
        </div>
      </div>

      {/* Enhanced Tools List with Improved Spacing */}
      <div className="mb-8">
        <h4 className="text-sm font-bold text-text-primary mb-4 uppercase tracking-wider group-hover:text-white transition-colors duration-300 flex items-center">
          <div className="w-2.5 h-2.5 rounded-full bg-success mr-3 group-hover:bg-white transition-colors duration-300 shadow-sm"></div>
          Available Tools
        </h4>
        <div className="flex flex-wrap gap-3">
          {displayTools.map((tool, index) => (
            <ToolBadge key={index} tool={tool} size="sm" />
          ))}
          {remainingToolsCount > 0 && (
            <span className="inline-flex items-center px-4 py-2 rounded-lg text-sm bg-gradient-to-r from-grey-700/60 to-grey-600/40 text-text-tertiary border border-grey-600/40 group-hover:border-blue-electric/30 group-hover:bg-gradient-to-r group-hover:from-blue-electric/15 group-hover:to-blue-electric/10 group-hover:text-text-secondary transition-all duration-300 font-medium shadow-sm">
              +{remainingToolsCount} more
            </span>
          )}
        </div>
      </div>

      {/* Enhanced Footer: Action Buttons with Professional Spacing */}
      <div className="flex justify-center mt-auto pt-6 border-t border-grey-700/30 group-hover:border-blue-electric/25 transition-colors duration-300">
        <div className="w-full max-w-60">
          <ButtonGroup
            onEdit={() => onEdit?.(persona.id)}
            onAddToTeam={() => onAddToTeam?.(persona.id)}
            size="sm"
          />
        </div>
      </div>
    </div>
  );
};