/**
 * ToolBadge component for displaying tool names in a pill-shaped badge.
 *
 * Used in the Agent Persona Library to show available tools
 * for each persona in a compact, scannable format.
 */

import React from 'react';
import { cn } from '../../utils/cn';

interface ToolBadgeProps {
  tool: string;
  size?: 'sm' | 'md';
  className?: string;
}

export const ToolBadge: React.FC<ToolBadgeProps> = ({ tool, size = 'md', className }) => {
  const sizeStyles = {
    sm: 'px-2.5 py-1 text-xs font-medium',
    md: 'px-3 py-1.5 text-xs font-semibold'
  };

  return (
    <span className={cn(
      "inline-flex items-center rounded-lg bg-gradient-to-r from-blue-electric/20 to-blue-nexus/15 text-blue-electric border border-blue-electric/20 backdrop-blur-sm transition-all duration-300 hover:from-blue-electric/30 hover:to-blue-nexus/25 hover:border-blue-electric/30 hover:scale-105 shadow-sm hover:shadow-electric",
      sizeStyles[size],
      className
    )}>
      <span className="tracking-wide">{tool}</span>
    </span>
  );
};