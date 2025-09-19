/**
 * Badge component with MakeIntellex design system styling.
 */

import React from 'react';
import { cn } from '../../utils/cn';

interface BadgeProps extends React.HTMLAttributes<HTMLSpanElement> {
  variant?: 'default' | 'secondary' | 'success' | 'destructive' | 'outline';
  className?: string;
  children: React.ReactNode;
}

export const Badge = React.forwardRef<HTMLSpanElement, BadgeProps>(
  ({ variant = 'default', className, children, ...props }, ref) => {
    const baseStyles = "inline-flex items-center rounded-md px-2 py-1 text-xs font-medium transition-colors";

    const variantStyles = {
      default: "bg-gray-600 text-gray-100",
      secondary: "bg-blue-electric/20 text-blue-electric",
      success: "bg-green-500/20 text-green-400",
      destructive: "bg-red-500/20 text-red-400",
      outline: "border border-gray-600 text-gray-300"
    };

    return (
      <span
        className={cn(
          baseStyles,
          variantStyles[variant],
          className
        )}
        ref={ref}
        {...props}
      >
        {children}
      </span>
    );
  }
);

Badge.displayName = "Badge";