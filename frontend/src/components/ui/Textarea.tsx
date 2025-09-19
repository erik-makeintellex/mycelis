/**
 * Standardized Textarea component for MakeIntellex design system.
 *
 * Provides consistent styling and behavior across all textarea inputs in the application.
 * Implements Phase X.1 specifications for unified form element appearance.
 */

import React from 'react';
import { cn } from '../../utils/cn';

interface TextareaProps extends React.TextareaHTMLAttributes<HTMLTextAreaElement> {
  className?: string;
}

export const Textarea = React.forwardRef<HTMLTextAreaElement, TextareaProps>(
  ({ className, ...props }, ref) => {
    return (
      <textarea
        className={cn(
          "bg-navy-deep border border-gray-600 rounded-md px-3 py-2 text-text-primary focus:ring-2 focus:ring-blue-electric focus:border-transparent w-full transition-colors resize-vertical",
          className
        )}
        ref={ref}
        {...props}
      />
    );
  }
);

Textarea.displayName = "Textarea";