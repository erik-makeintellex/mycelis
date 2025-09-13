/**
 * MYCELIS Platform - Professional Two-Column Layout
 * Implements the UI/UX Blueprint v1.0 specifications
 * Fixed sidebar (280px) + Main content area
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