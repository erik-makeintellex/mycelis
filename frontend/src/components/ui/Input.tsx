/**
 * Standardized Input component for MakeIntellex design system.
 *
 * Provides consistent styling and behavior across all form inputs in the application.
 * Implements Phase X.1 specifications for unified form element appearance.
 */

import React from 'react';
import { cn } from '../../utils/cn';

interface InputProps extends React.InputHTMLAttributes<HTMLInputElement> {
  className?: string;
}

export const Input = React.forwardRef<HTMLInputElement, InputProps>(
  ({ className, ...props }, ref) => {
    return (
      <input
        className={cn(
          "bg-navy-deep border border-gray-600 rounded-md px-3 py-2 text-text-primary focus:ring-2 focus:ring-blue-electric focus:border-transparent w-full transition-colors",
          className
        )}
        ref={ref}
        {...props}
      />
    );
  }
);

Input.displayName = "Input";