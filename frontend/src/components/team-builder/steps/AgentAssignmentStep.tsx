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

import React, { useEffect, useMemo, useRef, useState } from 'react';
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
  Target,
  AlertCircle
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
import { agentPersonasApi, type AgentPersona } from '../../../services/agentPersonas';

interface SelectableAgent {
  id: string;
  name: string;
  category: string;
  description: string;
  capabilities: string[];
  tools: string[];
  status: 'Active' | 'Inactive';
}

const ROLE_TEMPLATES = {
  relay: ['Researcher', 'Analyst', 'Writer', 'Reviewer'],
  pods: ['Specialist A', 'Specialist B', 'Specialist C', 'Specialist D'],
  hub: ['Coordinator', 'Subject Expert', 'Technical Specialist', 'Quality Reviewer'],
  custom: ['Agent', 'Agent', 'Agent', 'Agent']
};

interface AgentSelectorProps {
  agents: SelectableAgent[];
  isLoading: boolean;
  error: string | null;
  onReload: () => void;
  onSelectAgent: (agent: SelectableAgent) => void;
  selectedAgentIds: string[];
  maxSelections: number;
}

const AgentSelector: React.FC<AgentSelectorProps> = ({
  agents,
  isLoading,
  error,
  onReload,
  onSelectAgent,
  selectedAgentIds,
  maxSelections
}) => {
  const [searchTerm, setSearchTerm] = useState('');
  const [selectedCategory, setSelectedCategory] = useState('all');

  const categories = useMemo(() => {
    const unique = new Set<string>();
    agents.forEach(agent => {
      if (agent.category) {
        unique.add(agent.category);
      }
    });
    return ['all', ...Array.from(unique).sort()];
  }, [agents]);

  const filteredAgents = useMemo(() => {
    return agents.filter(agent => {
      const matchesSearch = agent.name.toLowerCase().includes(searchTerm.toLowerCase()) ||
        agent.description.toLowerCase().includes(searchTerm.toLowerCase());
      const matchesCategory = selectedCategory === 'all' || agent.category === selectedCategory;
      const notSelected = !selectedAgentIds.includes(agent.id);

      return matchesSearch && matchesCategory && notSelected;
    });
  }, [agents, searchTerm, selectedCategory, selectedAgentIds]);

  return (
    <div className="space-y-4">
      <div className="space-y-3">
        <div className="relative">
          <Search className="absolute left-3 top-1/2 transform -translate-y-1/2 w-4 h-4 text-gray-400" />
          <input
            type="text"
            placeholder="Search personas…"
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

      <div className="flex items-center justify-between text-sm text-text-tertiary">
        <span>Available personas</span>
        <span>
          {filteredAgents.length} / {Math.max(agents.length, selectedAgentIds.length + filteredAgents.length)}
        </span>
      </div>

      <div className="grid grid-cols-1 gap-4">
        {isLoading ? (
          <div className="text-center py-12 text-text-tertiary">
            <Users className="w-10 h-10 mx-auto mb-3 animate-pulse opacity-40" />
            <p>Loading personas…</p>
          </div>
        ) : error ? (
          <div className="text-center py-12 text-text-tertiary space-y-3">
            <AlertCircle className="w-10 h-10 mx-auto text-red-400" />
            <p>Failed to load personas. {error}</p>
            <Button size="sm" onClick={onReload}>Retry</Button>
          </div>
        ) : filteredAgents.length === 0 ? (
          <div className="text-center py-12 text-text-tertiary">
            <Users className="w-10 h-10 mx-auto mb-3 opacity-40" />
            <p>No personas match your filters.</p>
          </div>
        ) : (
          filteredAgents.map(agent => (
            <button
              key={agent.id}
              onClick={() => onSelectAgent(agent)}
              disabled={selectedAgentIds.includes(agent.id) || selectedAgentIds.length >= maxSelections}
              className={`text-left bg-navy-medium border border-gray-700 rounded-lg p-4 hover:border-blue-electric transition ${
                selectedAgentIds.includes(agent.id) ? 'opacity-50 cursor-not-allowed' : ''
              }`}
            >
              <div className="flex items-start justify-between">
                <div className="flex-1 min-w-0">
                  <h4 className="text-text-primary font-semibold truncate">{agent.name}</h4>
                  <p className="text-xs text-text-tertiary mt-1">{agent.category}</p>
                  <p className="text-sm text-text-secondary mt-2 line-clamp-2">
                    {agent.description}
                  </p>
                </div>
                <UserPlus className="w-4 h-4 text-blue-electric flex-shrink-0 ml-2" />
              </div>
              {agent.capabilities.length > 0 && (
                <div className="mt-3">
                  <h5 className="text-xs text-text-tertiary uppercase tracking-wide">Core capabilities</h5>
                  <div className="flex flex-wrap gap-2 mt-2">
                    {agent.capabilities.map(capability => (
                      <span key={capability} className="text-xs bg-navy-light/40 border border-gray-700 px-2 py-1 rounded-full text-text-secondary">
                        {capability}
                      </span>
                    ))}
                  </div>
                </div>
              )}
              {agent.tools.length > 0 && (
                <div className="mt-3">
                  <h5 className="text-xs text-text-tertiary uppercase tracking-wide">Tools</h5>
                  <div className="flex flex-wrap gap-2 mt-2">
                    {agent.tools.map(tool => (
                      <span key={tool} className="text-xs bg-navy-light/20 border border-gray-700 px-2 py-1 rounded-full text-text-tertiary">
                        {tool}
                      </span>
                    ))}
                  </div>
                </div>
              )}
            </button>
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
        {workflowType === 'relay' && renderSequentialWorkflow()}
        {workflowType === 'pods' && renderParallelWorkflow()}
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
  const [availableAgents, setAvailableAgents] = useState<SelectableAgent[]>([]);
  const [isLoadingAgents, setIsLoadingAgents] = useState(false);
  const [agentLoadError, setAgentLoadError] = useState<string | null>(null);

  const agentRolesRef = useRef(agentRoles);
  agentRolesRef.current = agentRoles;

  const loadAgents = async () => {
    setIsLoadingAgents(true);
    setAgentLoadError(null);
    try {
      const response = await agentPersonasApi.listPersonas({ limit: 50, is_active: true, sort_by: 'name' });
      const transformed = response.personas.map(transformPersonaToSelectable);
      setAvailableAgents(transformed);
    } catch (error) {
      setAgentLoadError(error instanceof Error ? error.message : 'Unable to load personas');
      setAvailableAgents([]);
    } finally {
      setIsLoadingAgents(false);
    }
  };

  useEffect(() => {
    void loadAgents();
  }, []);

  const selectedAgentIds = agentRoles.map(role => role.agentId);
  const availableRoles = getAvailableRoles();

  const handleSelectAgent = (agent: SelectableAgent) => {
    if (agentRoles.length < teamBasics.maxSize) {
      addAgentRole(agent.id, agent.name);

      const roleIndex = agentRoles.length;
      const roleTemplates = ROLE_TEMPLATES[workflowConfig.type as keyof typeof ROLE_TEMPLATES] || ROLE_TEMPLATES.custom;
      const suggestedRole = roleTemplates[roleIndex] || 'Agent';

      setTimeout(() => {
        const latestRoles = agentRolesRef.current;
        const newRole = latestRoles.find(r => r.agentId === agent.id);
        if (newRole) {
          updateAgentRole(newRole.id, { role: suggestedRole });
        }
      }, 0);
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

      <div className="flex-1 overflow-y-auto p-6 space-y-6">
        <div className="bg-purple-500/10 border border-purple-500/30 rounded-lg p-4">
          <h3 className="font-medium text-purple-400 mb-2">
            {workflowConfig.type?.charAt(0).toUpperCase() + workflowConfig.type?.slice(1)} Workflow
          </h3>
          <p className="text-sm text-text-secondary">
            {workflowConfig.description}
          </p>
        </div>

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

        {showAgentSelector && (
          <div className="border border-gray-700 rounded-lg p-4 bg-navy-deep/80">
            <AgentSelector
              agents={availableAgents}
              isLoading={isLoadingAgents}
              error={agentLoadError}
              onReload={loadAgents}
              onSelectAgent={handleSelectAgent}
              selectedAgentIds={selectedAgentIds}
              maxSelections={teamBasics.maxSize}
            />
          </div>
        )}

        <div className="space-y-4">
          {agentRoles.map((role, index) => (
            <div key={role.id} className="border border-gray-700 rounded-lg p-4 bg-navy-medium">
              <div className="flex justify-between items-start">
                <div className="flex items-center space-x-3">
                  <div className="w-10 h-10 bg-green-500/20 border border-green-500/30 rounded-full flex items-center justify-center text-green-400 font-semibold">
                    {index + 1}
                  </div>
                  <div>
                    <div className="text-text-primary font-semibold text-sm">
                      {role.agentName || 'Unassigned Agent'}
                    </div>
                    <div className="text-xs text-text-tertiary">
                      {role.role || 'Select role'}
                    </div>
                  </div>
                </div>

                <div className="flex space-x-2">
                  <button
                    onClick={() => handleMoveUp(role.id)}
                    disabled={index === 0}
                    className="w-8 h-8 flex items-center justify-center rounded border border-gray-600 bg-navy-light hover:border-blue-electric disabled:opacity-40"
                    title="Move up"
                  >
                    <ChevronUp className="w-4 h-4" />
                  </button>
                  <button
                    onClick={() => handleMoveDown(role.id)}
                    disabled={index === agentRoles.length - 1}
                    className="w-8 h-8 flex items-center justify-center rounded border border-gray-600 bg-navy-light hover:border-blue-electric disabled:opacity-40"
                    title="Move down"
                  >
                    <ChevronDown className="w-4 h-4" />
                  </button>
                  <button
                    onClick={() => handleRemoveAgent(role.id)}
                    className="w-8 h-8 flex items-center justify-center rounded border border-gray-600 bg-navy-light hover:border-red-500"
                    title="Remove agent"
                  >
                    <X className="w-4 h-4" />
                  </button>
                </div>
              </div>

              <div className="mt-4 grid grid-cols-1 md:grid-cols-2 gap-4">
                <div>
                  <label className="text-xs text-text-tertiary uppercase tracking-wide">Assigned Role</label>
                  <select
                    value={role.role || ''}
                    onChange={(event) => handleRoleChange(role.id, event.target.value)}
                    className="w-full bg-navy-light border border-gray-600 rounded-lg px-3 py-2 text-text-primary focus:border-blue-electric focus:outline-none"
                  >
                    <option value="">Select role…</option>
                    {availableRoles.map(availableRole => (
                      <option key={availableRole} value={availableRole}>
                        {availableRole.charAt(0).toUpperCase() + availableRole.slice(1)}
                      </option>
                    ))}
                  </select>
                </div>

                <div>
                  <label className="text-xs text-text-tertiary uppercase tracking-wide">Settings</label>
                  <button className="w-full bg-navy-light border border-gray-600 rounded-lg px-3 py-2 text-text-secondary flex items-center justify-between">
                    <span>Configure agent</span>
                    <Settings className="w-4 h-4" />
                  </button>
                </div>
              </div>
            </div>
          ))}
        </div>

        <WorkflowVisualization agentRoles={agentRoles} workflowType={workflowConfig.type} />
      </div>

      <div className="border-t border-gray-700 p-6 bg-navy-deep flex justify-between items-center">
        <Button variant="ghost" onClick={previousStep}>
          ← Back to Lead Charter
        </Button>
        <div className="flex items-center space-x-2 text-sm text-text-tertiary">
          {canProceed ? (
            <>
              <Users className="w-4 h-4 text-green-400" />
              <span>{agentRoles.length} agents assigned</span>
            </>
          ) : (
            <>
              <AlertCircle className="w-4 h-4 text-yellow-400" />
              <span>Add at least one agent to continue</span>
            </>
          )}
        </div>
        <Button onClick={handleNext} disabled={!canProceed}>
          Continue to Guidelines →
        </Button>
      </div>
    </div>
  );
};

function transformPersonaToSelectable(persona: AgentPersona): SelectableAgent {
  const metadataCapabilities = Array.isArray(persona.metadata?.capabilities)
    ? persona.metadata?.capabilities as string[]
    : [];
  const metadataResponsibilities = Array.isArray(persona.metadata?.responsibilities)
    ? persona.metadata?.responsibilities as string[]
    : [];
  const capabilities = metadataCapabilities.length > 0 ? metadataCapabilities : metadataResponsibilities;

  const description = persona.description
    || (typeof persona.metadata?.summary === 'string' ? persona.metadata?.summary : '')
    || 'Persona configured via meta agent.';

  return {
    id: persona.persona_id,
    name: persona.name,
    category: persona.category || 'General',
    description,
    capabilities,
    tools: persona.allowed_tools || [],
    status: persona.is_active ? 'Active' : 'Inactive'
  };
}
