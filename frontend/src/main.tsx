import React from 'react'
import ReactDOM from 'react-dom/client'
import { BrowserRouter } from 'react-router-dom'
import App from './App.tsx'
import { QueryProvider } from './providers/QueryProvider.tsx'
import { LicenseProvider } from './providers/LicenseProvider'
import { ErrorBoundary } from './components/ErrorBoundary.tsx'
import './index.css'

/**
 * Application entry point and provider configuration.
 *
 * This file bootstraps the React application with all necessary providers
 * and global configurations. It establishes the provider hierarchy that
 * enables core platform functionality including error boundaries, API
 * caching, and client-side routing.
 *
 * Key Features:
 * - React StrictMode for development debugging and future compatibility
 * - Error boundary wrapper for graceful error handling and user feedback
 * - React Query provider for server state management and API caching
 * - React Router for client-side routing and navigation
 * - Global CSS imports for MakeIntellex design system
 *
 * The provider stack follows best practices by wrapping error handling
 * at the outermost level, followed by data management, and routing
 * configuration before rendering the main application component.
 *
 * @returns {void} Renders the application to the DOM root element
 */
ReactDOM.createRoot(document.getElementById('root')!).render(
  <React.StrictMode>
    <ErrorBoundary>
      <LicenseProvider>
        <QueryProvider>
          <BrowserRouter>
            <App />
          </BrowserRouter>
        </QueryProvider>
      </LicenseProvider>
    </ErrorBoundary>
  </React.StrictMode>,
)
