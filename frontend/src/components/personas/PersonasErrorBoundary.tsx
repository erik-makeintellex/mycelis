/**
 * Error boundary component for Agent Personas page providing graceful error handling.
 *
 * Wraps the Agent Personas interface to catch and handle React errors, preventing
 * complete page crashes and providing user-friendly error messages with recovery options.
 * Essential for maintaining UI stability in production environments.
 *
 * @returns {JSX.Element} Error boundary wrapper with fallback UI for error states
 */

import React, { ErrorInfo } from 'react';
import { ExclamationTriangleIcon } from '@heroicons/react/24/outline';

interface PersonasErrorBoundaryProps {
  children: React.ReactNode;
}

interface PersonasErrorBoundaryState {
  hasError: boolean;
  error?: Error;
}

export class PersonasErrorBoundary extends React.Component<
  PersonasErrorBoundaryProps,
  PersonasErrorBoundaryState
> {
  constructor(props: PersonasErrorBoundaryProps) {
    super(props);
    this.state = { hasError: false };
  }

  static getDerivedStateFromError(error: Error): PersonasErrorBoundaryState {
    return { hasError: true, error };
  }

  componentDidCatch(error: Error, errorInfo: ErrorInfo): void {
    console.error('AgentPersonas error:', error, errorInfo);
  }

  render(): React.ReactNode {
    if (this.state.hasError) {
      return (
        <div className="max-w-6xl mx-auto">
          <div className="card text-center py-12">
            <div className="w-16 h-16 rounded-full bg-red-500/10 flex items-center justify-center mx-auto mb-4">
              <ExclamationTriangleIcon className="w-6 h-6 text-red-400" style={{ width: '24px', height: '24px', minWidth: '24px', minHeight: '24px' }} />
            </div>
            <h3 className="text-lg font-medium text-primary mb-2">Something went wrong</h3>
            <p className="text-secondary mb-6">
              There was an error loading the Agent Personas page. The error has been logged.
            </p>
            <button
              onClick={() => window.location.reload()}
              className="btn btn-secondary"
            >
              Reload Page
            </button>
          </div>
        </div>
      );
    }

    return this.props.children;
  }
}