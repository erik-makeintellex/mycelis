/**
 * React Query provider with optimized configuration for Mycelis platform.
 *
 * Configures the global React Query client with platform-specific defaults
 * for caching, retries, and data synchronization. Provides the foundation
 * for all API state management throughout the application with intelligent
 * error handling and performance optimizations.
 *
 * Key Features:
 * - Optimized cache timing with 5-minute stale time and 10-minute garbage collection
 * - Intelligent retry logic that avoids retrying client errors (4xx status codes)
 * - Background refetching on reconnection and mount for fresh data
 * - Development tools integration for debugging and monitoring
 * - Platform-specific configurations for reliable agent operation monitoring
 *
 * The provider wraps the entire application to enable consistent API state
 * management across all components, supporting real-time updates and
 * efficient data synchronization required by the Four Pillars architecture.
 */

import React from 'react';
import { QueryClient, QueryClientProvider } from '@tanstack/react-query';
import { ReactQueryDevtools } from '@tanstack/react-query-devtools';

// Create a client with optimized defaults
const queryClient = new QueryClient({
  defaultOptions: {
    queries: {
      staleTime: 5 * 60 * 1000, // 5 minutes
      gcTime: 10 * 60 * 1000, // 10 minutes
      retry: (failureCount, error: any) => {
        // Don't retry on 4xx errors
        if (error?.status >= 400 && error?.status < 500) {
          return false;
        }
        // Retry up to 3 times for other errors
        return failureCount < 3;
      },
      refetchOnWindowFocus: false,
      refetchOnMount: true,
      refetchOnReconnect: true,
    },
    mutations: {
      retry: 1,
    },
  },
});

interface QueryProviderProps {
  children: React.ReactNode;
}

/**
 * React Query provider component for global API state management.
 *
 * Wraps the application with React Query client configuration and provides
 * access to query and mutation utilities throughout the component tree.
 * Includes development tools for debugging and monitoring query behavior.
 *
 * @param {Object} props - Component props
 * @param {React.ReactNode} props.children - Child components to wrap with query provider
 * @returns {JSX.Element} Provider component with query client and development tools
 */
export const QueryProvider: React.FC<QueryProviderProps> = ({ children }) => {
  return (
    <QueryClientProvider client={queryClient}>
      {children}
      {/* Show React Query DevTools in development */}
      {import.meta.env?.DEV && (
        <ReactQueryDevtools 
          initialIsOpen={false}
        />
      )}
    </QueryClientProvider>
  );
};

export { queryClient };