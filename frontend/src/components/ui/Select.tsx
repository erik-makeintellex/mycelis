/**
 * Standardized Select component for MakeIntellex design system.
 *
 * Provides consistent styling and behavior across all select inputs in the application.
 * Implements Phase X.1 specifications for unified form element appearance.
 */

import React from 'react';
import { cn } from '../../utils/cn';

interface SelectProps {
  id?: string;
  value: string;
  onChange: (value: string) => void;
  disabled?: boolean;
  placeholder?: string;
  required?: boolean;
  className?: string;
  children: React.ReactNode;
}

interface SelectOptionProps {
  value: string;
  children: React.ReactNode;
}

const SelectRoot = React.forwardRef<HTMLSelectElement, SelectProps>(
  ({ className, children, value, onChange, placeholder, ...props }, ref) => {
    return (
      <select
        className={cn(
          "bg-navy-deep border border-gray-600 rounded-md px-3 py-2 text-text-primary focus:ring-2 focus:ring-blue-electric focus:border-transparent w-full transition-colors",
          !value && "text-text-secondary",
          className
        )}
        ref={ref}
        value={value}
        onChange={(e) => onChange(e.target.value)}
        {...props}
      >
        {placeholder && (
          <option value="" disabled className="text-text-secondary">
            {placeholder}
          </option>
        )}
        {children}
      </select>
    );
  }
);

const SelectOption: React.FC<SelectOptionProps> = ({ value, children }) => {
  return (
    <option value={value} className="text-text-primary bg-navy-deep">
      {children}
    </option>
  );
};

SelectRoot.displayName = "Select";

export const Select = Object.assign(SelectRoot, {
  Option: SelectOption
});