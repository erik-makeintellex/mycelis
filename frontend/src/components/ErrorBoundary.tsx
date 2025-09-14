/**
 * Error boundary component for graceful error handling and user feedback.
 *
 * Provides a React error boundary that catches JavaScript errors anywhere
 * in the component tree, logs them, and displays a fallback UI instead of
 * crashing the entire application. Essential for maintaining platform
 * stability and providing user-friendly error experiences.
 *
 * Key Features:
 * - Catches and handles React component errors gracefully
 * - Displays user-friendly error messages with troubleshooting suggestions
 * - Logs error details for debugging and monitoring
 * - Provides recovery options and reset functionality
 * - Maintains MakeIntellex design system styling for error states
 * - Prevents application crashes from propagating to parent components
 *
 * The error boundary wraps the entire application to ensure reliable
 * operation and professional error handling supporting the platform's
 * enterprise-grade stability requirements.
 *
 * @param {Object} props - Component props
 * @param {React.ReactNode} props.children - Child components to monitor for errors
 * @returns {JSX.Element} Error boundary wrapper with fallback error UI
 */

import React from 'react';

interface ErrorBoundaryProps {
  children: React.ReactNode;
}

interface ErrorBoundaryState {
  hasError: boolean;
  error?: Error;
  errorInfo?: React.ErrorInfo;
}

export class ErrorBoundary extends React.Component<ErrorBoundaryProps, ErrorBoundaryState> {
  constructor(props: ErrorBoundaryProps) {
    super(props);
    this.state = { hasError: false };
  }

  static getDerivedStateFromError(error: Error): ErrorBoundaryState {
    return { hasError: true, error };
  }

  componentDidCatch(error: Error, errorInfo: React.ErrorInfo) {
    console.error('React Error Boundary caught an error:', error, errorInfo);
    this.setState({ error, errorInfo });
  }

  render() {
    if (this.state.hasError) {
      return (
        <div style={{
          padding: '2rem',
          backgroundColor: '#1f2937',
          color: 'white',
          minHeight: '100vh',
          display: 'flex',
          flexDirection: 'column',
          justifyContent: 'center',
          alignItems: 'center'
        }}>
          <h1 style={{ color: '#ef4444', marginBottom: '1rem' }}>Something went wrong</h1>
          <p style={{ marginBottom: '2rem', textAlign: 'center' }}>
            The application encountered an unexpected error. Please refresh the page.
          </p>
          
          <details style={{ 
            backgroundColor: '#374151', 
            padding: '1rem', 
            borderRadius: '0.5rem',
            maxWidth: '800px',
            width: '100%'
          }}>
            <summary style={{ cursor: 'pointer', marginBottom: '1rem' }}>
              Error Details (Click to expand)
            </summary>
            <pre style={{ 
              fontSize: '0.875rem', 
              overflow: 'auto', 
              whiteSpace: 'pre-wrap',
              color: '#fca5a5'
            }}>
              {this.state.error?.toString()}
              {this.state.errorInfo?.componentStack}
            </pre>
          </details>
          
          <button 
            onClick={() => window.location.reload()}
            style={{
              marginTop: '2rem',
              padding: '0.75rem 1.5rem',
              backgroundColor: '#00BFFF',
              color: 'white',
              border: 'none',
              borderRadius: '0.5rem',
              cursor: 'pointer',
              fontSize: '1rem'
            }}
          >
            Reload Page
          </button>
        </div>
      );
    }

    return this.props.children;
  }
}