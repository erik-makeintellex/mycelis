/**
 * Validation dashboard metrics component.
 *
 * Displays key behavioral testing statistics in a grid layout with
 * animated status indicators and visual metrics for test monitoring.
 *
 * @param stats - Test statistics object with counts for different test states
 * @returns {JSX.Element} Dashboard metrics grid with animated status indicators
 */

import React from 'react';
import {
  CheckCircleIcon,
  ExclamationTriangleIcon,
  ClockIcon,
  BeakerIcon
} from '@heroicons/react/24/outline';
import { Card, CardHeader, CardContent } from './ui/Card';

interface TestStats {
  passed: number;
  failed: number;
  running: number;
  total: number;
}

interface ValidationDashboardProps {
  stats: TestStats;
}

export const ValidationDashboard: React.FC<ValidationDashboardProps> = ({ stats }) => {
  const successRate = stats.total > 0 ? Math.round((stats.passed / stats.total) * 100) : 0;

  return (
    <Card>
      <CardHeader>
        <h1 style={{
          fontSize: '2.25rem',
          fontWeight: 'bold',
          color: 'white',
          marginBottom: '0.5rem'
        }}>
          Agent Validation Dashboard
        </h1>
        <p style={{
          color: '#8FA8CC',
          fontSize: '1.25rem'
        }}>
          Behavioral test results and Four Pillars compliance monitoring
        </p>
      </CardHeader>

      <CardContent>
        <div style={{
          display: 'grid',
          gridTemplateColumns: 'repeat(auto-fit, minmax(200px, 1fr))',
          gap: '1rem'
        }}>
          <div className="bg-navy-medium/50 rounded-lg p-4">
            <div className="flex items-center gap-2 mb-2">
              <CheckCircleIcon className="w-5 h-5 text-green-400" style={{width: '1.25rem', height: '1.25rem'}} />
              <span className="font-medium text-primary">Passed</span>
            </div>
            <p className="text-2xl font-bold text-green-400">{stats.passed}</p>
          </div>

          <div className="bg-navy-medium/50 rounded-lg p-4">
            <div className="flex items-center gap-2 mb-2">
              <ExclamationTriangleIcon className="w-5 h-5 text-red-400" style={{width: '1.25rem', height: '1.25rem'}} />
              <span className="font-medium text-primary">Failed</span>
            </div>
            <p className="text-2xl font-bold text-red-400">{stats.failed}</p>
          </div>

          <div className="bg-navy-medium/50 rounded-lg p-4">
            <div className="flex items-center gap-2 mb-2">
              <ClockIcon className="w-5 h-5 text-blue-electric animate-pulse" style={{width: '1.25rem', height: '1.25rem'}} />
              <span className="font-medium text-primary">Running</span>
            </div>
            <p className="text-2xl font-bold text-blue-electric">{stats.running}</p>
          </div>

          <div className="bg-navy-medium/50 rounded-lg p-4">
            <div className="flex items-center gap-2 mb-2">
              <BeakerIcon className="w-5 h-5 text-purple-400" style={{width: '1.25rem', height: '1.25rem'}} />
              <span className="font-medium text-primary">Total Tests</span>
            </div>
            <p className="text-2xl font-bold text-purple-400">{stats.total}</p>
          </div>

          <div className="bg-navy-medium/50 rounded-lg p-4">
            <div className="flex items-center gap-2 mb-2">
              <CheckCircleIcon className="w-5 h-5 text-blue-electric" style={{width: '1.25rem', height: '1.25rem'}} />
              <span className="font-medium text-primary">Success Rate</span>
            </div>
            <p className="text-2xl font-bold text-blue-electric">{successRate}%</p>
          </div>
        </div>
      </CardContent>
    </Card>
  );
};