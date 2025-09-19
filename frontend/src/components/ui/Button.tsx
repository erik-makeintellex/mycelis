/**
 * Button component with MakeIntellex design system styling.
 */

import React from 'react';
import { cn } from '../../utils/cn';

interface ButtonProps extends React.ButtonHTMLAttributes<HTMLButtonElement> {
  variant?: 'primary' | 'secondary' | 'ghost';
  size?: 'sm' | 'md' | 'lg';
  className?: string;
  children: React.ReactNode;
}

export const Button = React.forwardRef<HTMLButtonElement, ButtonProps>(
  ({ variant = 'primary', size = 'md', className, children, ...props }, ref) => {
    const baseStyles = "inline-flex items-center justify-center rounded-lg font-semibold transition-all duration-300 focus:outline-none focus:ring-2 focus:ring-blue-electric focus:ring-offset-2 focus:ring-offset-navy-deep focus:ring-opacity-60 disabled:opacity-50 disabled:pointer-events-none transform hover:scale-[1.02] active:scale-[0.98] group";

    const variantStyles = {
      primary: "bg-gradient-to-r from-blue-electric to-blue-electric/90 text-navy-deep hover:from-blue-electric/90 hover:to-blue-electric/80 shadow-lg shadow-blue-electric/20 hover:shadow-blue-electric/30 border border-blue-electric/20",
      secondary: "bg-gradient-to-r from-gray-700/80 to-gray-600/60 text-text-primary hover:from-gray-600/90 hover:to-gray-500/70 border border-gray-600/50 hover:border-gray-500/70 shadow-md hover:shadow-lg",
      ghost: "text-text-secondary hover:text-text-primary hover:bg-gradient-to-r hover:from-navy-medium/50 hover:to-navy-light/30 border border-transparent hover:border-gray-600/30"
    };

    const sizeStyles = {
      sm: "h-9 px-4 text-xs tracking-wide",
      md: "h-11 px-5 text-sm tracking-wide",
      lg: "h-13 px-7 text-base tracking-wide"
    };

    return (
      <button
        className={cn(
          baseStyles,
          variantStyles[variant],
          sizeStyles[size],
          className
        )}
        ref={ref}
        {...props}
      >
        {children}
      </button>
    );
  }
);

Button.displayName = "Button";