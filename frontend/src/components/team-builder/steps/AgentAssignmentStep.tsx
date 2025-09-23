/**
 * AgentAssignmentStep - Step 3 of team building wizard
 *
 * Features:
 * - Agent selection from available personas
 * - Role assignment within chosen workflow
 * - Visual workflow diagram with assigned agents
 * - Drag-and-drop role ordering
 * - Agent configuration per role
 * - Real-time workflow visualization
 */

import React, { useState, useEffect } from 'react';
import {
  Users,
  Plus,
  X,
  ChevronUp,
  ChevronDown,
  Settings,
  Search,
  UserPlus,
  ArrowRight,
  Network,
  Target
} from 'lucide-react';
import {
  useAgentRoleContext,
  useWorkflowContext,
  useTeamContext,
  useStepContext,
  useValidationContext,
  type AgentRole
} from '../../../contexts/TeamBuilderWorkflow';
import { Button } from '../../ui/Button';

// Mock agent personas data (would come from API)
const AVAILABLE_AGENTS = [
  {
    id: 'research-analyst-001',
    name: 'Market Research Analyst',
    category: 'Research & Analysis',
    description: 'Specialized in comprehensive market research, competitive analysis, and industry trend identification',
    capabilities: ['Market analysis', 'Competitive intelligence', 'Data synthesis', 'Trend identification'],
    tools: ['web_search', 'data_analysis', 'market_scanner', 'report_generator'],
    status: 'Active'
  },
  {
    id: 'content-writer-001',
    name: 'Technical Documentation Writer',
    category: 'Content & Documentation',
    description: 'Creates comprehensive technical documentation, API guides, and user manuals',
    capabilities: ['Technical writing', 'API documentation', 'User guides', 'Content structuring'],
    tools: ['write_text_file', 'markdown_processor', 'template_engine', 'version_control'],
    status: 'Active'
  },
  {
    id: 'financial-analyst-001',
    name: 'Financial Portfolio Analyzer',
    category: 'Financial Analysis',
    description: 'Advanced financial modeling, portfolio optimization, and risk assessment specialist',
    capabilities: ['Portfolio analysis', 'Risk assessment', 'Financial modeling', 'Investment research'],
    tools: ['financial_calculator', 'risk_analyzer', 'portfolio_optimizer', 'market_data'],
    status: 'Active'
  },
  {
    id: 'executive-summarizer-001',
    name: 'Executive Summarizer',
    category: 'Executive Communication',
    description: 'Generates executive-ready reports and summaries with actionable insights',
    capabilities: ['Executive reporting', 'Data synthesis', 'Strategic insights', 'Decision support'],
    tools: ['report_generator', 'data_visualization', 'executive_templates', 'insight_engine'],
    status: 'Active'
  },
  {
    id: 'data-processor-001',
    name: 'Data Processing Engine',
    category: 'Data Processing',
    description: 'Handles large-scale data transformation, cleaning, and analysis workflows',
    capabilities: ['Data transformation', 'Quality assessment', 'Batch processing', 'Pipeline automation'],
    tools: ['data_processor', 'quality_checker', 'transformation_engine', 'pipeline_manager'],
    status: 'Active'
  }
];

const ROLE_TEMPLATES = {
  sequential: ['Researcher', 'Analyst', 'Writer', 'Reviewer'],
  parallel: ['Specialist A', 'Specialist B', 'Specialist C', 'Specialist D'],
  hub: ['Coordinator', 'Subject Expert', 'Technical Specialist', 'Quality Reviewer'],
  custom: ['Agent', 'Agent', 'Agent', 'Agent']
};

interface AgentSelectorProps {
  onSelectAgent: (agent: any) => void;
  selectedAgentIds: string[];
  maxSelections: number;
}

const AgentSelector: React.FC<AgentSelectorProps> = ({
  onSelectAgent,
  selectedAgentIds,
  maxSelections
}) => {
  const [searchTerm, setSearchTerm] = useState('');
  const [selectedCategory, setSelectedCategory] = useState('all');

  const categories = ['all', ...new Set(AVAILABLE_AGENTS.map(agent => agent.category))];

  const filteredAgents = AVAILABLE_AGENTS.filter(agent => {
    const matchesSearch = agent.name.toLowerCase().includes(searchTerm.toLowerCase()) ||
                         agent.description.toLowerCase().includes(searchTerm.toLowerCase());
    const matchesCategory = selectedCategory === 'all' || agent.category === selectedCategory;
    const notSelected = !selectedAgentIds.includes(agent.id);

    return matchesSearch && matchesCategory && notSelected;
  });

  return (
    <div className="space-y-4">
      {/* Search and Filter */}
      <div className="space-y-3">
        <div className="relative">
          <Search className="absolute left-3 top-1/2 transform -translate-y-1/2 w-4 h-4 text-gray-400" />
          <input
            type="text"
            placeholder="Search agents..."
            value={searchTerm}
            onChange={(e) => setSearchTerm(e.target.value)}
            className="w-full bg-navy-medium border border-gray-600 rounded-lg pl-10 pr-4 py-2 text-text-primary placeholder-text-tertiary focus:border-blue-electric focus:outline-none"
          />
        </div>

        <select
          value={selectedCategory}
          onChange={(e) => setSelectedCategory(e.target.value)}
          className="w-full bg-navy-medium border border-gray-600 rounded-lg px-3 py-2 text-text-primary focus:border-blue-electric focus:outline-none"
        >
          {categories.map(category => (
            <option key={category} value={category}>
              {category === 'all' ? 'All Categories' : category}
            </option>
          ))}
        </select>
      </div>

      {/* Agent List */}
      <div className="space-y-2 max-h-64 overflow-y-auto">
        {filteredAgents.length === 0 ? (
          <div className="text-center py-8 text-text-tertiary">
            <Users className="w-8 h-8 mx-auto mb-2 opacity-50" />
            <p>No available agents found</p>
          </div>
        ) : (
          filteredAgents.map(agent => (
            <div
              key={agent.id}
              className="border border-gray-600 rounded-lg p-3 hover:border-blue-electric/50 cursor-pointer transition-colors"
              onClick={() => onSelectAgent(agent)}
            >
              <div className="flex items-start justify-between">
                <div className="flex-1 min-w-0">
                  <h4 className="font-medium text-text-primary truncate">{agent.name}</h4>
                  <p className="text-xs text-text-tertiary mt-1">{agent.category}</p>
                  <p className="text-sm text-text-secondary mt-2 line-clamp-2">
                    {agent.description}
                  </p>
                </div>
                <UserPlus className="w-4 h-4 text-blue-electric flex-shrink-0 ml-2" />
              </div>
            </div>
          ))
        )}
      </div>

      <div className="text-xs text-text-tertiary">
        {selectedAgentIds.length}/{maxSelections} agents selected
      </div>
    </div>
  );
};

interface WorkflowVisualizationProps {
  agentRoles: AgentRole[];
  workflowType: string;
}

const WorkflowVisualization: React.FC<WorkflowVisualizationProps> = ({
  agentRoles,
  workflowType
}) => {
  const renderSequentialWorkflow = () => (
    <div className="flex items-center justify-center space-x-3">
      {agentRoles.map((role, index) => (
        <React.Fragment key={role.id}>
          <div className="flex flex-col items-center space-y-2">
            <div className="w-16 h-12 bg-blue-500 rounded-lg flex items-center justify-center text-white text-xs font-bold">
              {role.agentName ? role.agentName.substring(0, 8) : `Role ${index + 1}`}
            </div>
            <div className="text-xs text-text-tertiary text-center">{role.role}</div>
          </div>
          {index < agentRoles.length - 1 && (
            <ArrowRight className="w-4 h-4 text-gray-400" />
          )}
        </React.Fragment>
      ))}
      {agentRoles.length > 0 && (
        <>
          <ArrowRight className="w-4 h-4 text-gray-400" />
          <div className="w-12 h-12 bg-gray-600 rounded-full flex items-center justify-center">
            <Users className="w-6 h-6 text-white" />
          </div>
        </>
      )}
    </div>
  );

  const renderParallelWorkflow = () => (
    <div className="flex flex-col items-center space-y-4">
      <div className="w-12 h-12 bg-gray-600 rounded-full flex items-center justify-center">
        <Target className="w-6 h-6 text-white" />
      </div>
      <div className="grid grid-cols-2 gap-4">
        {agentRoles.map((role, index) => (
          <div key={role.id} className="flex flex-col items-center space-y-2">
            <div className="w-16 h-12 bg-green-500 rounded-lg flex items-center justify-center text-white text-xs font-bold">
              {role.agentName ? role.agentName.substring(0, 8) : `Role ${index + 1}`}
            </div>
            <div className="text-xs text-text-tertiary text-center">{role.role}</div>
          </div>
        ))}
      </div>
      <div className="w-12 h-12 bg-gray-600 rounded-full flex items-center justify-center">
        <Users className="w-6 h-6 text-white" />
      </div>
    </div>
  );

  const renderHubWorkflow = () => {
    const coordinator = agentRoles.find(role => role.role === 'Coordinator') || agentRoles[0];
    const specialists = agentRoles.filter(role => role.role !== 'Coordinator');

    return (
      <div className="flex flex-col items-center space-y-4">
        {coordinator && (
          <div className="flex flex-col items-center space-y-2">
            <div className="w-20 h-12 bg-orange-500 rounded-lg flex items-center justify-center text-white text-xs font-bold">
              {coordinator.agentName ? coordinator.agentName.substring(0, 8) : 'COORD'}
            </div>
            <div className="text-xs text-text-tertiary text-center">{coordinator.role}</div>
          </div>
        )}
        <div className="grid grid-cols-3 gap-4">
          {specialists.map((role, index) => (
            <div key={role.id} className="flex flex-col items-center space-y-2">
              <div className="w-16 h-12 bg-purple-500 rounded-lg flex items-center justify-center text-white text-xs font-bold">
                {role.agentName ? role.agentName.substring(0, 8) : `S${index + 1}`}
              </div>
              <div className="text-xs text-text-tertiary text-center">{role.role}</div>
            </div>
          ))}
        </div>
        <div className="w-12 h-12 bg-gray-600 rounded-full flex items-center justify-center">
          <Users className="w-6 h-6 text-white" />
        </div>
      </div>
    );
  };

  if (agentRoles.length === 0) {
    return (
      <div className="flex items-center justify-center h-32 text-text-tertiary">
        <div className="text-center">
          <Network className="w-8 h-8 mx-auto mb-2 opacity-50" />
          <p>Add agents to see workflow visualization</p>
        </div>
      </div>
    );
  }

  return (
    <div className="bg-navy-light/20 border border-gray-600/30 rounded-lg p-6">
      <h4 className="text-sm font-medium text-text-primary mb-4 text-center">
        Workflow Visualization
      </h4>
      <div className="min-h-32">
        {workflowType === 'sequential' && renderSequentialWorkflow()}
        {workflowType === 'parallel' && renderParallelWorkflow()}
        {workflowType === 'hub' && renderHubWorkflow()}
        {workflowType === 'custom' && renderSequentialWorkflow()}
      </div>
    </div>
  );
};

export const AgentAssignmentStep: React.FC = () => {
  const { teamBasics } = useTeamContext();
  const { workflowConfig } = useWorkflowContext();
  const {
    agentRoles,
    addAgentRole,
    removeAgentRole,
    updateAgentRole,
    reorderAgentRoles,
    getAvailableRoles
  } = useAgentRoleContext();
  const { nextStep, previousStep, markStepComplete } = useStepContext();
  const { validateCurrentStep } = useValidationContext();

  const [showAgentSelector, setShowAgentSelector] = useState(false);

  const selectedAgentIds = agentRoles.map(role => role.agentId);
  const availableRoles = getAvailableRoles();

  const handleSelectAgent = (agent: any) => {
    if (agentRoles.length < teamBasics.maxSize) {
      addAgentRole(agent.id, agent.name);

      // Auto-assign role based on workflow type and position
      const roleIndex = agentRoles.length;
      const roleTemplates = ROLE_TEMPLATES[workflowConfig.type as keyof typeof ROLE_TEMPLATES] || ROLE_TEMPLATES.custom;
      const suggestedRole = roleTemplates[roleIndex] || 'Agent';

      // Update the role after a brief delay to ensure it's added first
      setTimeout(() => {
        const newRole = agentRoles.find(r => r.agentId === agent.id);
        if (newRole) {
          updateAgentRole(newRole.id, { role: suggestedRole });
        }
      }, 100);
    }
    setShowAgentSelector(false);
  };

  const handleRemoveAgent = (roleId: string) => {
    removeAgentRole(roleId);
  };

  const handleRoleChange = (roleId: string, newRole: string) => {
    updateAgentRole(roleId, { role: newRole });
  };

  const handleMoveUp = (roleId: string) => {
    const currentIndex = agentRoles.findIndex(role => role.id === roleId);
    if (currentIndex > 0) {
      const newOrder = [...agentRoles];
      [newOrder[currentIndex - 1], newOrder[currentIndex]] = [newOrder[currentIndex], newOrder[currentIndex - 1]];
      reorderAgentRoles(newOrder.map(role => role.id));
    }
  };

  const handleMoveDown = (roleId: string) => {
    const currentIndex = agentRoles.findIndex(role => role.id === roleId);
    if (currentIndex < agentRoles.length - 1) {
      const newOrder = [...agentRoles];
      [newOrder[currentIndex], newOrder[currentIndex + 1]] = [newOrder[currentIndex + 1], newOrder[currentIndex]];
      reorderAgentRoles(newOrder.map(role => role.id));
    }
  };

  const handleNext = () => {
    const errors = validateCurrentStep();
    if (errors.length === 0) {
      markStepComplete('agents');
      nextStep();
    }
  };

  const canProceed = agentRoles.length > 0 && agentRoles.length <= teamBasics.maxSize;

  return (
    <div className="h-full flex flex-col">
      {/* Header */}
      <div className="bg-navy-medium border-b border-gray-700 p-6">
        <div className="flex items-center space-x-3 mb-4">
          <div className="p-2 bg-green-500/20 rounded-lg">
            <Users className="w-6 h-6 text-green-400" />
          </div>
          <div>
            <h2 className="text-2xl font-bold text-text-primary">Agent Assignment</h2>
            <p className="text-text-secondary">Select and configure agents for your team</p>
          </div>
        </div>

        <div className="flex items-center space-x-2 text-sm text-text-tertiary">
          <span>Step 3 of 6</span>
          <span>•</span>
          <span className={canProceed ? 'text-green-400' : 'text-yellow-400'}>
            {agentRoles.length}/{teamBasics.maxSize} agents assigned
          </span>
        </div>
      </div>

      {/* Content */}
      <div className="flex-1 overflow-y-auto p-6 space-y-6">
        {/* Workflow Info */}
        <div className="bg-purple-500/10 border border-purple-500/30 rounded-lg p-4">
          <h3 className="font-medium text-purple-400 mb-2">
            {workflowConfig.type?.charAt(0).toUpperCase() + workflowConfig.type?.slice(1)} Workflow
          </h3>
          <p className="text-sm text-text-secondary">
            {workflowConfig.description}
          </p>
        </div>

        {/* Add Agent Button */}
        <div className="flex justify-between items-center">
          <h3 className="text-lg font-semibold text-text-primary">Team Members</h3>
          <Button
            onClick={() => setShowAgentSelector(!showAgentSelector)}
            disabled={agentRoles.length >= teamBasics.maxSize}
            className="flex items-center space-x-2"
            size="sm"
          >
            <Plus className="w-4 h-4" />
            <span>Add Agent</span>
          </Button>
        </div>

        {/* Agent Selector */}
        {showAgentSelector && (
          <div className="border border-gray-600/30 rounded-lg p-4">
            <div className="flex justify-between items-center mb-4">
              <h4 className="font-medium text-text-primary">Select Agent</h4>
              <button
                onClick={() => setShowAgentSelector(false)}
                className="text-gray-400 hover:text-white"
              >
                <X className="w-4 h-4" />
              </button>
            </div>
            <AgentSelector
              onSelectAgent={handleSelectAgent}
              selectedAgentIds={selectedAgentIds}
              maxSelections={teamBasics.maxSize}
            />
          </div>
        )}

        {/* Assigned Agents */}
        <div className="space-y-3">
          {agentRoles.length === 0 ? (
            <div className="text-center py-12 border-2 border-dashed border-gray-600 rounded-lg">
              <Users className="w-12 h-12 text-gray-400 mx-auto mb-4" />
              <p className="text-text-secondary mb-2">No agents assigned yet</p>
              <p className="text-text-tertiary text-sm">Click "Add Agent" to start building your team</p>
            </div>
          ) : (
            agentRoles.map((role, index) => (
              <div key={role.id} className="border border-gray-600 rounded-lg p-4">
                <div className="flex items-center justify-between">
                  <div className="flex items-center space-x-4 flex-1">
                    <div className="flex flex-col space-y-1">
                      <button
                        onClick={() => handleMoveUp(role.id)}
                        disabled={index === 0}
                        className="text-gray-400 hover:text-white disabled:opacity-30 disabled:cursor-not-allowed"
                      >
                        <ChevronUp className="w-4 h-4" />
                      </button>
                      <button
                        onClick={() => handleMoveDown(role.id)}
                        disabled={index === agentRoles.length - 1}
                        className="text-gray-400 hover:text-white disabled:opacity-30 disabled:cursor-not-allowed"
                      >
                        <ChevronDown className="w-4 h-4" />
                      </button>
                    </div>

                    <div className="flex-1">
                      <h4 className="font-medium text-text-primary">{role.agentName}</h4>
                      <div className="flex items-center space-x-4 mt-2">
                        <div className="flex items-center space-x-2">
                          <label className="text-sm text-text-tertiary">Role:</label>
                          <select
                            value={role.role}
                            onChange={(e) => handleRoleChange(role.id, e.target.value)}
                            className="bg-navy-medium border border-gray-600 rounded px-2 py-1 text-text-primary text-sm focus:border-blue-electric focus:outline-none"
                          >
                            {availableRoles.map(availableRole => (
                              <option key={availableRole} value={availableRole}>
                                {availableRole}
                              </option>
                            ))}
                          </select>
                        </div>
                        <div className="text-sm text-text-tertiary">
                          Position: {index + 1}
                        </div>
                      </div>
                    </div>
                  </div>

                  <div className="flex items-center space-x-2">
                    <button
                      onClick={() => {/* TODO: Configure agent */}}
                      className="text-gray-400 hover:text-white"
                      title="Configure agent"
                    >
                      <Settings className="w-4 h-4" />
                    </button>
                    <button
                      onClick={() => handleRemoveAgent(role.id)}
                      className="text-red-400 hover:text-red-300"
                      title="Remove agent"
                    >
                      <X className="w-4 h-4" />
                    </button>
                  </div>
                </div>
              </div>
            ))
          )}
        </div>

        {/* Workflow Visualization */}
        <WorkflowVisualization agentRoles={agentRoles} workflowType={workflowConfig.type} />
      </div>

      {/* Footer Actions */}
      <div className="border-t border-gray-700 p-6">
        <div className="flex justify-between items-center">
          <Button
            onClick={previousStep}
            variant="ghost"
            size="lg"
            className="px-6"
          >
            ← Back to Workflow Type
          </Button>

          <Button
            onClick={handleNext}
            disabled={!canProceed}
            size="lg"
            className="px-8 py-3 font-semibold"
          >
            Continue to Data Flow →
          </Button>
        </div>
      </div>
    </div>
  );
};