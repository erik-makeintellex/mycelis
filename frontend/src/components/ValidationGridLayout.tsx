/**
 * Validation grid layout component.
 *
 * Provides a responsive CSS Grid layout for the Agent Validation dashboard
 * with test results table and MCP document detail viewer sections.
 *
 * @param testResultsSection - JSX element for the test results table
 * @param documentDetailSection - JSX element for the MCP document detail
 * @returns {JSX.Element} Grid layout with responsive sections
 */

import React from 'react';
import { DocumentTextIcon, CpuChipIcon } from '@heroicons/react/24/outline';
import { Card, CardHeader } from './ui/Card';

interface ValidationGridLayoutProps {
  testResultsSection: React.ReactNode;
  documentDetailSection: React.ReactNode;
}

export const ValidationGridLayout: React.FC<ValidationGridLayoutProps> = ({
  testResultsSection,
  documentDetailSection
}) => {
  return (
    <div className="validation-grid-layout">
      {/* Left Panel - Test Results Table */}
      <Card style={{ gridArea: 'test-results' }}>
        <CardHeader>
          <div style={{
            display: 'flex',
            alignItems: 'center',
            gap: '0.5rem'
          }}>
            <DocumentTextIcon className="w-5 h-5 text-blue-electric" style={{width: '1.25rem', height: '1.25rem'}} />
            <h2 style={{
              fontSize: '1.125rem',
              fontWeight: '600',
              color: 'white'
            }}>
              Behavioral Test Results
            </h2>
          </div>
          <p style={{
            color: '#8FA8CC',
            fontSize: '0.875rem',
            marginTop: '0.5rem'
          }}>
            Agent behavioral validation and Four Pillars compliance tests
          </p>
        </CardHeader>
        {testResultsSection}
      </Card>

      {/* Right Panel - MCP Document Detail */}
      <Card style={{ gridArea: 'mcp-detail' }}>
        <CardHeader>
          <div style={{
            display: 'flex',
            alignItems: 'center',
            gap: '0.5rem'
          }}>
            <CpuChipIcon className="w-5 h-5 text-blue-electric" style={{width: '1.25rem', height: '1.25rem'}} />
            <h2 style={{
              fontSize: '1.125rem',
              fontWeight: '600',
              color: 'white'
            }}>
              MCP Document Detail
            </h2>
          </div>
          <p style={{
            color: '#8FA8CC',
            fontSize: '0.875rem',
            marginTop: '0.5rem'
          }}>
            Turn-by-turn agent execution trace and reasoning
          </p>
        </CardHeader>
        {documentDetailSection}
      </Card>
    </div>
  );
};