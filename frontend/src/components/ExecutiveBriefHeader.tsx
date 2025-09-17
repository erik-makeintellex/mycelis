/**
 * Executive Brief page header component.
 *
 * Displays the page title and description for the Executive Brief interface.
 * Follows MakeIntellex design system with navy-deep background and proper
 * typography hierarchy using Inter font.
 *
 * @returns {JSX.Element} Header section with title and subtitle
 */

import React from 'react';

export const ExecutiveBriefHeader: React.FC = () => {
  return (
    <div style={{ marginBottom: '2rem' }}>
      <h1 style={{
        fontSize: '3rem',
        fontWeight: 'bold',
        color: 'white',
        marginBottom: '0.5rem'
      }}>
        Executive Brief
      </h1>
      <p style={{
        color: '#8FA8CC',
        fontSize: '1.375rem'
      }}>
        Deploy and manage AI teams for executive briefings and analysis.
      </p>
    </div>
  );
};