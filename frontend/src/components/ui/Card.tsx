/**
 * Card UI Component System for MYCELIS Platform
 *
 * Implements the "Contained Information Cards" design theme with consistent
 * styling using MakeIntellex design system colors and Tailwind CSS.
 *
 * Key Features:
 * - CardHeader for titles and header content
 * - CardContent for main content area
 * - Consistent navy-medium background with gray borders
 * - Shadow and rounded corners for visual depth
 * - Full responsive design compatibility
 *
 * @returns {JSX.Element} Reusable card components
 */

import React from 'react';

interface CardProps {
  children: React.ReactNode;
  className?: string;
  style?: React.CSSProperties;
}

interface CardHeaderProps {
  children: React.ReactNode;
  className?: string;
}

interface CardContentProps {
  children: React.ReactNode;
  className?: string;
}

/**
 * Main Card component with MakeIntellex styling
 */
export const Card: React.FC<CardProps> = ({ children, className = '', style }) => {
  return (
    <div className={`bg-navy-medium border border-gray-700 rounded-lg p-6 shadow-md ${className}`} style={style}>
      {children}
    </div>
  );
};

/**
 * Card Header section for titles and top content
 */
export const CardHeader: React.FC<CardHeaderProps> = ({ children, className = '' }) => {
  return (
    <div className={`mb-4 ${className}`}>
      {children}
    </div>
  );
};

/**
 * Card Content section for main body content
 */
export const CardContent: React.FC<CardContentProps> = ({ children, className = '' }) => {
  return (
    <div className={className}>
      {children}
    </div>
  );
};