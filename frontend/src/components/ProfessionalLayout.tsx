/**
 * Professional layout component implementing the Mycelis platform UI structure.
 *
 * Provides the primary two-column layout structure with a fixed sidebar
 * and main content area. Implements the MakeIntellex design system
 * specifications with consistent spacing, navigation, and visual hierarchy
 * throughout the application.
 *
 * Key Features:
 * - Fixed 280px sidebar for consistent navigation and status monitoring
 * - Responsive main content area with proper overflow handling
 * - MakeIntellex design system compliance with navy gradient theme
 * - Integrated sidebar with system status and navigation components
 * - Optimized layout for professional dashboard and workflow interfaces
 *
 * The layout serves as the foundation for all platform pages, providing
 * consistent user experience and supporting the professional appearance
 * required for executive-level agent workflow management.
 *
 * @param {Object} props - Component props
 * @param {React.ReactNode} props.children - Page content to render in main area
 * @returns {JSX.Element} Professional two-column layout with sidebar and content
 */

import React from 'react';
import { Sidebar } from './Sidebar';

interface ProfessionalLayoutProps {
  children: React.ReactNode;
}

export const ProfessionalLayout: React.FC<ProfessionalLayoutProps> = ({ children }) => {
  return (
    <div style={{ display: 'flex', height: '100vh', overflow: 'hidden' }}>
      {/* Fixed Sidebar - 280px width */}
      <div style={{ width: '280px', flexShrink: 0 }}>
        <Sidebar />
      </div>
      
      {/* Main Content Area - Scrollable */}
      <div
        className="bg-gradient-to-br from-navy-deep to-navy-medium"
        style={{
          flex: 1,
          overflowY: 'auto'
        }}
      >
        <main style={{ padding: '2rem' }}>
          {children}
        </main>
      </div>
    </div>
  );
};