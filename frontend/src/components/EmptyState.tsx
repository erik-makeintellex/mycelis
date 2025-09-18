/**
 * Reusable empty state component.
 *
 * Displays a consistent empty state pattern with icon, title, description,
 * and action button. Used across multiple tab views in the application.
 *
 * @param icon - React component for the empty state icon
 * @param title - Main title text for the empty state
 * @param description - Descriptive text explaining the empty state
 * @param actionText - Text for the action button
 * @param onAction - Callback function for the action button click
 * @returns {JSX.Element} Empty state card with action button
 */

import React from 'react';
import { RocketLaunchIcon } from '@heroicons/react/24/outline';

interface EmptyStateProps {
  icon: React.ComponentType<React.SVGProps<SVGSVGElement>>;
  title: string;
  description: string;
  actionText?: string;
  onAction: () => void;
}

export const EmptyState: React.FC<EmptyStateProps> = ({
  icon: Icon,
  title,
  description,
  actionText = 'Deploy a New Team',
  onAction
}) => {
  return (
    <div
      style={{
        backgroundColor: '#0D1A2E',
        borderRadius: '0.5rem',
        padding: '3rem',
        textAlign: 'center' as const,
        boxShadow: '0 10px 15px -3px rgba(0, 0, 0, 0.1), 0 4px 6px -2px rgba(0, 0, 0, 0.05)'
      }}
    >
      <Icon className="w-6 h-6 mx-auto mb-4" style={{
        color: '#6b7280',
        width: '24px',
        height: '24px',
        minWidth: '24px',
        minHeight: '24px'
      }} />
      <h3 style={{
        fontSize: title.includes('No active teams') ? '1.75rem' : '1.5rem',
        fontWeight: '600',
        color: 'white',
        marginBottom: '0.5rem'
      }}>
        {title}
      </h3>
      <p style={{
        color: '#9CA3AF',
        fontSize: '1.125rem',
        marginBottom: '1.5rem'
      }}>
        {description}
      </p>
      <button
        onClick={onAction}
        style={{
          display: 'inline-flex',
          alignItems: 'center',
          padding: '0.75rem 1.5rem',
          borderRadius: '0.5rem',
          fontSize: '1.125rem',
          fontWeight: '500',
          border: 'none',
          cursor: 'pointer',
          backgroundColor: '#00BFFF',
          color: '#0D1A2E',
          textDecoration: 'none'
        }}
      >
        <RocketLaunchIcon className="w-4 h-4 mr-2" />
        {actionText}
      </button>
    </div>
  );
};