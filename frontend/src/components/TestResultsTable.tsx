/**
 * MYCELIS Platform - Test Results Table Component
 * Displays behavioral test results with status indicators and selection functionality
 */

import React from 'react';
import { 
  CheckCircleIcon,
  ExclamationTriangleIcon,
  ClockIcon,
  CpuChipIcon
} from '@heroicons/react/24/outline';
import { BehaviorTest } from '../pages/AgentValidation';

interface TestResultsTableProps {
  tests: BehaviorTest[];
  onTestSelect: (test: BehaviorTest) => void;
  selectedTestId?: string;
}

export const TestResultsTable: React.FC<TestResultsTableProps> = ({
  tests,
  onTestSelect,
  selectedTestId
}) => {
  const formatDuration = (duration: number): string => {
    if (duration < 1) {
      return `${Math.round(duration * 1000)}ms`;
    }
    return `${duration.toFixed(1)}s`;
  };

  const formatLastRun = (dateString: string): string => {
    const date = new Date(dateString);
    const now = new Date();
    const diffInMs = now.getTime() - date.getTime();
    const diffInMin = Math.floor(diffInMs / (1000 * 60));
    
    if (diffInMin < 1) {
      return 'Just now';
    } else if (diffInMin < 60) {
      return `${diffInMin}m ago`;
    } else if (diffInMin < 1440) { // 24 hours
      return `${Math.floor(diffInMin / 60)}h ago`;
    } else {
      return date.toLocaleDateString();
    }
  };

  const getStatusIcon = (status: BehaviorTest['status']) => {
    switch (status) {
      case 'passed':
        return <CheckCircleIcon className="w-4 h-4 text-green-400" style={{width: '1rem', height: '1rem'}} />;
      case 'failed':
        return <ExclamationTriangleIcon className="w-4 h-4 text-red-400" style={{width: '1rem', height: '1rem'}} />;
      case 'running':
        return <ClockIcon className="w-4 h-4 text-blue-electric animate-pulse" style={{width: '1rem', height: '1rem'}} />;
      default:
        return <ClockIcon className="w-4 h-4 text-secondary" style={{width: '1rem', height: '1rem'}} />;
    }
  };

  const getStatusColor = (status: BehaviorTest['status']): string => {
    switch (status) {
      case 'passed':
        return 'text-green-400';
      case 'failed':
        return 'text-red-400';
      case 'running':
        return 'text-blue-electric';
      default:
        return 'text-secondary';
    }
  };

  const getPersonaIcon = (persona: string) => {
    // Use different backgrounds for different persona types
    if (persona.includes('Researcher')) {
      return 'bg-blue-400/20 text-blue-400';
    } else if (persona.includes('Summarizer')) {
      return 'bg-green-400/20 text-green-400';
    } else if (persona === 'Multiple Agents') {
      return 'bg-purple-400/20 text-purple-400';
    }
    return 'bg-gray-400/20 text-gray-400';
  };

  if (tests.length === 0) {
    return (
      <div className="text-center py-12">
        <div className="w-12 h-12 rounded-full bg-blue-electric/10 flex items-center justify-center mx-auto mb-4">
          <CpuChipIcon className="w-6 h-6 text-blue-electric" style={{width: '1.5rem', height: '1.5rem'}} />
        </div>
        <h3 className="text-lg font-medium text-primary mb-2">No Tests Available</h3>
        <p className="text-secondary">No behavioral tests have been configured yet</p>
      </div>
    );
  }

  return (
    <div className="space-y-3 max-h-[600px] overflow-y-auto">
      {tests.map((test) => (
        <div
          key={test.id}
          className={`
            p-4 rounded-lg border transition-all duration-200 cursor-pointer
            ${selectedTestId === test.id 
              ? 'bg-blue-electric/10 border-blue-electric/50 shadow-glow' 
              : 'bg-navy-medium/30 border-navy-medium/50 hover:border-blue-electric/30 hover:bg-navy-medium/50'
            }
          `}
          onClick={() => onTestSelect(test)}
        >
          {/* Test Header Row */}
          <div className="flex items-start justify-between mb-2">
            <div className="flex-1">
              <h4 className="font-medium text-primary text-sm mb-1">
                {test.name}
              </h4>
              <p className="text-xs text-secondary line-clamp-2">
                {test.description}
              </p>
            </div>
            <div className="flex items-center gap-1 ml-3">
              {getStatusIcon(test.status)}
              <span className={`text-xs capitalize ${getStatusColor(test.status)}`}>
                {test.status}
              </span>
            </div>
          </div>

          {/* Test Details Row */}
          <div className="flex items-center justify-between text-xs">
            <div className="flex items-center gap-2">
              <div className={`w-6 h-6 rounded-full flex items-center justify-center ${getPersonaIcon(test.persona)}`}>
                <CpuChipIcon className="w-3 h-3" style={{width: '0.75rem', height: '0.75rem'}} />
              </div>
              <span className="text-secondary">{test.persona}</span>
            </div>
            
            <div className="flex items-center gap-4 text-secondary">
              <span>{formatLastRun(test.lastRun)}</span>
              <span>{formatDuration(test.duration)}</span>
            </div>
          </div>

          {/* Progress Bar for Running Tests */}
          {test.status === 'running' && (
            <div className="mt-2">
              <div className="w-full bg-navy-deep rounded-full h-1">
                <div 
                  className="bg-blue-electric h-1 rounded-full animate-pulse"
                  style={{ width: '60%' }}
                />
              </div>
            </div>
          )}
        </div>
      ))}
    </div>
  );
};