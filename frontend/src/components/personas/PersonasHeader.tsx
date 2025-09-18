/**
 * Header component for Agent Personas page with stats and actions.
 *
 * Displays page title, summary statistics, API status warnings, and primary
 * actions for persona management. Provides key metrics for active agents,
 * total tools, and task readiness to give users quick operational insights.
 *
 * @param personas - Array of agent personas for statistics calculation
 * @param showApiError - Whether to display API connection warning
 * @param onCreateNew - Callback for creating new persona
 * @returns {JSX.Element} Complete header with stats and controls
 */

import React from 'react';
import { useNavigate } from 'react-router-dom';
import {
  PlusIcon,
  CogIcon,
  ExclamationTriangleIcon,
  CpuChipIcon,
  WrenchScrewdriverIcon,
  CheckCircleIcon
} from '@heroicons/react/24/outline';
import { type AgentPersona } from '../../services/agentPersonas';

interface PersonasHeaderProps {
  personas: AgentPersona[];
  showApiError: boolean;
  onCreateNew: () => void;
}

export const PersonasHeader: React.FC<PersonasHeaderProps> = ({
  personas,
  showApiError
}) => {
  const navigate = useNavigate();

  const handleCreateNew = () => {
    navigate('/agent-personas/new');
  };
  return (
    <div className="card mb-6">
      <div className="flex items-center gap-3 mb-4">
        <div className="w-8 h-8 rounded-xl bg-blue-electric/20 flex items-center justify-center">
          <CpuChipIcon className="w-4 h-4 text-blue-electric" style={{ width: '16px', height: '16px', minWidth: '16px', minHeight: '16px' }} />
        </div>
        <div className="flex-1">
          <h1 className="text-2xl font-bold text-primary">AI Agent Personas</h1>
          <p className="text-secondary">Manage and configure your AI agents' personalities and capabilities</p>
        </div>
        <button className="btn btn-primary" onClick={handleCreateNew}>
          <PlusIcon className="w-4 h-4" style={{ width: '16px', height: '16px', minWidth: '16px', minHeight: '16px' }} />
          Create New Agent
        </button>
      </div>

      {/* API Status Warning */}
      {showApiError && (
        <div className="bg-yellow-500/10 border border-yellow-500/30 rounded-lg p-4 mb-4">
          <div className="flex items-start gap-3">
            <ExclamationTriangleIcon className="w-5 h-5 text-yellow-400 mt-0.5" style={{ width: '20px', height: '20px', minWidth: '20px', minHeight: '20px' }} />
            <div className="flex-1">
              <h3 className="font-semibold text-yellow-400 mb-1">API Connection Issue</h3>
              <p className="text-sm text-secondary">
                Unable to connect to the agent personas API. Showing demo data from the database.
                The agents are still functional for task execution.
              </p>
            </div>
          </div>
        </div>
      )}

      {/* Summary Stats */}
      <div className="grid grid-cols-1 md:grid-cols-4 gap-4">
        <div className="bg-navy-medium/50 rounded-lg p-4">
          <div className="flex items-center gap-2 mb-2">
            <CheckCircleIcon className="w-5 h-5 text-green-400" style={{ width: '20px', height: '20px', minWidth: '20px', minHeight: '20px' }} />
            <span className="font-medium text-primary">Active Agents</span>
          </div>
          <p className="text-2xl font-bold text-green-400">
            {personas.filter(p => p.is_active).length}
          </p>
        </div>

        <div className="bg-navy-medium/50 rounded-lg p-4">
          <div className="flex items-center gap-2 mb-2">
            <CogIcon className="w-5 h-5 text-blue-electric" style={{ width: '20px', height: '20px', minWidth: '20px', minHeight: '20px' }} />
            <span className="font-medium text-primary">Total Agents</span>
          </div>
          <p className="text-2xl font-bold text-blue-electric">{personas.length}</p>
        </div>

        <div className="bg-navy-medium/50 rounded-lg p-4">
          <div className="flex items-center gap-2 mb-2">
            <WrenchScrewdriverIcon className="w-5 h-5 text-purple-400" style={{ width: '20px', height: '20px', minWidth: '20px', minHeight: '20px' }} />
            <span className="font-medium text-primary">Total Tools</span>
          </div>
          <p className="text-2xl font-bold text-purple-400">
            {personas.reduce((sum, p) => sum + p.allowed_tools.length, 0)}
          </p>
        </div>

        <div className="bg-navy-medium/50 rounded-lg p-4">
          <div className="flex items-center gap-2 mb-2">
            <CheckCircleIcon className="w-5 h-5 text-blue-electric" style={{ width: '20px', height: '20px', minWidth: '20px', minHeight: '20px' }} />
            <span className="font-medium text-primary">Ready for Tasks</span>
          </div>
          <p className="text-2xl font-bold text-blue-electric">
            {personas.filter(p => p.is_active && p.allowed_tools.length > 0).length}
          </p>
        </div>
      </div>
    </div>
  );
};