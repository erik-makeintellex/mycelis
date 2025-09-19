/**
 * ButtonGroup component with professional visual hierarchy.
 * Designed for action groups with clear primary/secondary distinction.
 */

import React from 'react';
import { Edit3, Plus } from 'lucide-react';
import { cn } from '../../utils/cn';

interface ButtonGroupProps {
  onEdit?: () => void;
  onAddToTeam?: () => void;
  editLabel?: string;
  addLabel?: string;
  size?: 'sm' | 'md' | 'lg';
  disabled?: boolean;
  className?: string;
}

export const ButtonGroup: React.FC<ButtonGroupProps> = ({
  onEdit,
  onAddToTeam,
  editLabel = "Edit",
  addLabel = "Add to Team",
  size = 'sm',
  disabled = false,
  className
}) => {
  const baseButtonStyles = "inline-flex items-center justify-center rounded-lg font-semibold transition-all duration-300 focus:outline-none focus:ring-2 focus:ring-blue-electric focus:ring-offset-2 focus:ring-offset-navy-deep focus:ring-opacity-60 disabled:opacity-50 disabled:pointer-events-none transform hover:scale-[1.02] active:scale-[0.98] group";

  // Secondary button: subtle border-only design until hover
  const secondaryStyles = "text-text-secondary hover:text-text-primary border border-gray-600/40 hover:border-gray-500/60 hover:bg-gradient-to-r hover:from-gray-700/30 hover:to-gray-600/20 hover:shadow-md";

  // Primary button: prominent with accent color
  const primaryStyles = "bg-gradient-to-r from-blue-electric to-blue-electric/90 text-navy-deep hover:from-blue-electric/90 hover:to-blue-electric/80 shadow-lg shadow-blue-electric/20 hover:shadow-blue-electric/30 border border-blue-electric/20";

  const sizeStyles = {
    sm: "h-6 px-2 text-xs tracking-wide gap-1",
    md: "h-7 px-3 text-xs tracking-wide gap-1.5",
    lg: "h-8 px-4 text-sm tracking-wide gap-2"
  };

  const iconSizes = {
    sm: "w-2.5 h-2.5",
    md: "w-3 h-3",
    lg: "w-3.5 h-3.5"
  };

  return (
    <div className={cn("flex items-center justify-center gap-2 w-full", className)}>
      {onEdit && (
        <button
          onClick={onEdit}
          disabled={disabled}
          className={cn(
            baseButtonStyles,
            secondaryStyles,
            sizeStyles[size],
            "flex-1"
          )}
          aria-label={editLabel}
        >
          <Edit3 className={cn(iconSizes[size], "transition-transform group-hover:rotate-3")} />
          <span>{editLabel}</span>
        </button>
      )}

      {onAddToTeam && (
        <button
          onClick={onAddToTeam}
          disabled={disabled}
          className={cn(
            baseButtonStyles,
            primaryStyles,
            sizeStyles[size],
            "flex-1"
          )}
          aria-label={addLabel}
        >
          <Plus className={cn(iconSizes[size], "transition-transform group-hover:rotate-90")} />
          <span>{addLabel}</span>
        </button>
      )}
    </div>
  );
};

ButtonGroup.displayName = "ButtonGroup";