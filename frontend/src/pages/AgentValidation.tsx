/**
 * MYCELIS Platform - Agent Validation Dashboard (Refactored)
 * Static UI scaffolding for behavioral test results and MCP document viewing
 */

import React, { useState, useEffect } from 'react';
import { ClockIcon, BeakerIcon, PlayIcon } from '@heroicons/react/24/outline';
import { ValidationDashboard } from '../components/ValidationDashboard';
import { ValidationGridLayout } from '../components/ValidationGridLayout';
import { useValidationContent } from '../components/ValidationContent';
import { Card, CardContent } from '../components/ui/Card';

import { mockBehaviorTests, mockMcpDocuments } from '../data/mockValidationData';

// Re-export interfaces from ValidationContent
export type { BehaviorTest, MockMcpDocument } from '../components/ValidationContent';

export const AgentValidation: React.FC = () => {
  const [selectedTestId, setSelectedTestId] = useState<string | null>(null);
  const [isLoading, setIsLoading] = useState(true);

  // Simulate loading delay
  useEffect(() => {
    const timer = setTimeout(() => {
      setIsLoading(false);
      // Auto-select first test for demo purposes
      if (mockBehaviorTests.length > 0) {
        setSelectedTestId(mockBehaviorTests[0].id);
      }
    }, 1000);

    return () => clearTimeout(timer);
  }, []);

  const getStatusStats = () => {
    const stats = mockBehaviorTests.reduce((acc, test) => {
      acc[test.status]++;
      return acc;
    }, { passed: 0, failed: 0, running: 0 } as Record<string, number>);

    const passed = stats.passed || 0;
    const failed = stats.failed || 0;
    const running = stats.running || 0;

    return { passed, failed, running, total: mockBehaviorTests.length };
  };

  const stats = getStatusStats();

  if (isLoading) {
    return (
      <div className="max-w-7xl mx-auto">
        <div className="flex items-center justify-center py-20">
          <div className="flex items-center gap-3 text-blue-electric">
            <ClockIcon className="w-8 h-8 animate-pulse" style={{ width: '32px', height: '32px', minWidth: '32px', minHeight: '32px' }} />
            <span className="text-lg">Loading Agent Validation Dashboard...</span>
          </div>
        </div>
      </div>
    );
  }

  const validationContent = useValidationContent({
    behaviorTests: mockBehaviorTests,
    mcpDocuments: mockMcpDocuments,
    selectedTestId,
    onTestSelect: setSelectedTestId
  });

  return (
    <div className="max-w-7xl mx-auto">
      {/* Header */}
      <Card className="mb-6">
        <CardContent>
          <div className="flex items-center gap-3 mb-4">
            <div className="w-12 h-12 rounded-xl bg-blue-electric/20 flex items-center justify-center">
              <BeakerIcon className="w-6 h-6 text-blue-electric" style={{ width: '24px', height: '24px', minWidth: '24px', minHeight: '24px' }} />
            </div>
            <div className="flex-1">
              <h1 className="text-2xl font-bold text-primary">Agent Validation Dashboard</h1>
              <p className="text-secondary">Monitor behavioral tests and validate agent compliance with Four Pillars architecture</p>
            </div>
            <button className="btn btn-primary">
              <PlayIcon className="w-4 h-4" style={{ width: '16px', height: '16px', minWidth: '16px', minHeight: '16px' }} />
              Run All Tests
            </button>
          </div>
        </CardContent>
      </Card>

      {/* Dashboard Metrics */}
      <div className="mb-6">
        <ValidationDashboard stats={stats} />
      </div>

      {/* Main Content Grid */}
      <ValidationGridLayout
        testResultsSection={validationContent.testResultsSection}
        documentDetailSection={validationContent.documentDetailSection}
      />

      <style>{`
        .validation-grid-layout {
          display: grid;
          grid-template-areas:
            "test-results mcp-detail";
          grid-template-columns: 1fr 1fr;
          gap: 1.5rem;
        }

        @media (max-width: 1024px) {
          .validation-grid-layout {
            grid-template-areas:
              "test-results"
              "mcp-detail";
            grid-template-columns: 1fr;
            gap: 1.5rem;
          }
        }
      `}</style>
    </div>
  );
};