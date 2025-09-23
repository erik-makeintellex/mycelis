/**
 * DataFlowStep - Step 4 of team building wizard
 *
 * Configures data flow and communication patterns:
 * - NATS channel configuration and routing
 * - Inter-agent communication protocols
 * - Data persistence and storage options
 * - Integration with external systems
 * - MCP (Model Context Protocol) profile assignments
 */

import React, { useEffect, useState } from 'react';
import { Share2, Database, Settings, Zap, Shield, CheckCircle, AlertTriangle } from 'lucide-react';
import { useDataFlowContext, useStepContext, useAgentRoleContext, useWorkflowContext } from '../../../contexts/TeamBuilderWorkflow';
import { Input } from '../../ui/Input';
// import { Textarea } from '../../ui/Textarea';
import { Button } from '../../ui/Button';
import { useMcpProfiles } from '../../../hooks/useApi';
import type { MCPProfile } from '../../../services/types';

interface DataFlowPattern {
  id: string;
  name: string;
  description: string;
  icon: React.ReactNode;
  channelPattern: string;
  benefits: string[];
  complexity: 'simple' | 'moderate' | 'advanced';
}


interface StorageOption {
  id: string;
  name: string;
  description: string;
  icon: React.ReactNode;
  retention: string;
  searchable: boolean;
}

const DATA_FLOW_PATTERNS: DataFlowPattern[] = [
  {
    id: 'sequential_flow',
    name: 'Sequential Processing',
    description: 'Data flows linearly from one agent to the next in defined order',
    icon: <Share2 className="w-5 h-5" />,
    channelPattern: 'mycelis.team.{team_id}.sequential.{step}',
    benefits: ['Predictable flow', 'Error isolation', 'Easy debugging'],
    complexity: 'simple'
  },
  {
    id: 'parallel_processing',
    name: 'Parallel Processing',
    description: 'Multiple agents process data simultaneously, results aggregated',
    icon: <Zap className="w-5 h-5" />,
    channelPattern: 'mycelis.team.{team_id}.parallel.{agent_id}',
    benefits: ['Faster processing', 'Concurrent execution', 'Scalable'],
    complexity: 'moderate'
  },
  {
    id: 'hub_spoke',
    name: 'Hub & Spoke',
    description: 'Central coordinator distributes work and collects results',
    icon: <Database className="w-5 h-5" />,
    channelPattern: 'mycelis.team.{team_id}.hub.{direction}',
    benefits: ['Central control', 'Load balancing', 'Result aggregation'],
    complexity: 'moderate'
  },
  {
    id: 'event_driven',
    name: 'Event-Driven Flow',
    description: 'Agents react to events and trigger cascading workflows',
    icon: <Settings className="w-5 h-5" />,
    channelPattern: 'mycelis.team.{team_id}.events.{event_type}',
    benefits: ['Reactive processing', 'Dynamic workflows', 'Event sourcing'],
    complexity: 'advanced'
  }
];


const STORAGE_OPTIONS: StorageOption[] = [
  {
    id: 'database_storage',
    name: 'Database Storage',
    description: 'Store results in PostgreSQL with full indexing and search',
    icon: <Database className="w-4 h-4" />,
    retention: 'Permanent',
    searchable: true
  },
  {
    id: 'file_storage',
    name: 'File Storage',
    description: 'Save outputs as files in organized directory structure',
    icon: <Share2 className="w-4 h-4" />,
    retention: 'Configurable',
    searchable: false
  },
  {
    id: 'hybrid_storage',
    name: 'Hybrid Storage',
    description: 'Metadata in database, large files in storage',
    icon: <Settings className="w-4 h-4" />,
    retention: 'Mixed',
    searchable: true
  }
];

export const DataFlowStep: React.FC = () => {
  const { dataFlowConfig, updateDataFlowConfig } = useDataFlowContext();
  const { nextStep, markStepComplete } = useStepContext();
  const { agentRoles, updateAgentMCPProfile } = useAgentRoleContext();
  const { workflowConfig } = useWorkflowContext();
  const {
    data: mcpProfileList,
    isLoading: isLoadingMcpProfiles,
    isError: isMcpProfilesError,
  } = useMcpProfiles();
  const mcpProfiles: MCPProfile[] = mcpProfileList?.items ?? [];

  // Local state for form management
  const [localConfig, setLocalConfig] = useState(dataFlowConfig);
  const [hasUnsavedChanges, setHasUnsavedChanges] = useState(false);
  const assignedAgentCount = agentRoles.filter(role => Boolean(role.mcpProfileId)).length;
  const allAgentsHaveMcp = agentRoles.length > 0 && assignedAgentCount === agentRoles.length;

  // Sync local state with context
  useEffect(() => {
    setLocalConfig(dataFlowConfig);
    setHasUnsavedChanges(false);
  }, [dataFlowConfig]);

  // Auto-save debounced updates
  useEffect(() => {
    const timeoutId = setTimeout(() => {
      if (hasUnsavedChanges) {
        updateDataFlowConfig(localConfig);
        setHasUnsavedChanges(false);
      }
    }, 500);

    return () => clearTimeout(timeoutId);
  }, [localConfig, hasUnsavedChanges, updateDataFlowConfig]);

  const handleConfigChange = (field: string, value: any) => {
    setLocalConfig((prev: any) => ({ ...prev, [field]: value }));
    setHasUnsavedChanges(true);
  };

  const handlePatternSelect = (pattern: DataFlowPattern) => {
    handleConfigChange('selectedPattern', pattern);
    handleConfigChange('natsChannelPattern', pattern.channelPattern);
  };

  const handleStorageSelect = (storage: StorageOption) => {
    handleConfigChange('storageConfig', {
      ...localConfig.storageConfig,
      type: storage.id,
      retention: storage.retention,
      searchable: storage.searchable
    });
  };

  const handleMCPProfileAssign = (roleId: string, profileId: string) => {
    const role = agentRoles.find(item => item.id === roleId);
    if (!role) {
      return;
    }

    const nextProfileId = role.mcpProfileId === profileId ? null : profileId;
    updateAgentMCPProfile(roleId, nextProfileId);
  };

  const handleNext = () => {
    // Force save current data
    updateDataFlowConfig(localConfig);

    // Validate step
    const hasPattern = localConfig.selectedPattern;
    const hasStorage = localConfig.storageConfig?.type;

    if (hasPattern && hasStorage && allAgentsHaveMcp) {
      markStepComplete('dataflow');
      nextStep();
    }
  };

  const canProceed = Boolean(localConfig.selectedPattern && localConfig.storageConfig?.type && allAgentsHaveMcp);

  return (
    <div className="h-full flex flex-col">
      {/* Header */}
      <div className="bg-navy-medium border-b border-gray-700 p-6">
        <div className="flex items-center space-x-3 mb-4">
          <div className="p-2 bg-green-500/20 rounded-lg">
            <Share2 className="w-6 h-6 text-green-400" />
          </div>
          <div>
            <h2 className="text-2xl font-bold text-text-primary">Data Flow Configuration</h2>
            <p className="text-text-secondary">Configure communication patterns and tool access</p>
          </div>
        </div>

        {/* Progress indicator */}
        <div className="flex items-center space-x-2 text-sm text-text-tertiary">
          <span>Step 4 of 6</span>
          <span>•</span>
          <span className={canProceed ? 'text-green-400' : 'text-yellow-400'}>
            {canProceed ? 'Configuration complete' : 'Configure data flow and tool access'}
          </span>
        </div>
      </div>

      {/* Form Content */}
      <div className="flex-1 overflow-y-auto p-6 space-y-8">

        {/* Data Flow Pattern Selection */}
        <div className="space-y-4">
          <h3 className="text-lg font-semibold text-text-primary flex items-center space-x-2">
            <Share2 className="w-5 h-5 text-green-400" />
            <span>Data Flow Pattern</span>
          </h3>

          <p className="text-text-secondary text-sm">
            Choose how data flows between agents based on your workflow type: {workflowConfig.type?.replace('_', ' ')}
          </p>

          <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
            {DATA_FLOW_PATTERNS.map((pattern) => (
              <button
                key={pattern.id}
                onClick={() => handlePatternSelect(pattern)}
                className={`
                  text-left p-4 rounded-lg border-2 transition-all
                  ${localConfig.selectedPattern?.id === pattern.id
                    ? 'bg-green-500/10 border-green-500/50 ring-2 ring-green-500/20'
                    : 'bg-navy-medium/50 border-gray-600/30 hover:border-green-500/30 hover:bg-green-500/5'
                  }
                `}
              >
                <div className="flex items-start space-x-3 mb-3">
                  <div className="flex-shrink-0 text-green-400">
                    {pattern.icon}
                  </div>
                  <div className="flex-1">
                    <div className="flex items-center justify-between mb-1">
                      <h4 className="font-medium text-text-primary">{pattern.name}</h4>
                      <span className={`text-xs px-2 py-0.5 rounded ${
                        pattern.complexity === 'simple' ? 'bg-green-500/20 text-green-400' :
                        pattern.complexity === 'moderate' ? 'bg-yellow-500/20 text-yellow-400' :
                        'bg-red-500/20 text-red-400'
                      }`}>
                        {pattern.complexity}
                      </span>
                    </div>
                    <p className="text-sm text-text-secondary mb-2">{pattern.description}</p>
                  </div>
                </div>

                <div className="space-y-2">
                  <div className="text-xs text-text-tertiary">
                    <span className="font-medium">Channel Pattern:</span>
                    <code className="ml-1 bg-gray-700/50 px-1 rounded text-blue-300">
                      {pattern.channelPattern}
                    </code>
                  </div>

                  <div className="flex flex-wrap gap-1">
                    {pattern.benefits.slice(0, 2).map((benefit, index) => (
                      <span key={index} className="text-xs bg-gray-600/50 text-text-tertiary px-2 py-0.5 rounded">
                        {benefit}
                      </span>
                    ))}
                  </div>
                </div>
              </button>
            ))}
          </div>
        </div>

        {/* NATS Configuration */}
        {localConfig.selectedPattern && (
          <div className="space-y-3">
            <h4 className="font-medium text-text-primary flex items-center space-x-2">
              <Settings className="w-4 h-4 text-blue-electric" />
              <span>NATS Channel Configuration</span>
            </h4>

            <div className="bg-navy-light/20 border border-gray-600/30 rounded-lg p-4">
              <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                <div>
                  <label className="block text-sm font-medium text-text-secondary mb-2">
                    Channel Prefix
                  </label>
                  <Input
                    type="text"
                    value={localConfig.natsChannelPrefix || ''}
                    onChange={(e) => handleConfigChange('natsChannelPrefix', e.target.value)}
                    placeholder="mycelis.team.custom"
                    className="text-sm"
                  />
                  <p className="text-xs text-text-tertiary mt-1">
                    Custom prefix for NATS channels (optional)
                  </p>
                </div>

                <div>
                  <label className="block text-sm font-medium text-text-secondary mb-2">
                    Timeout (seconds)
                  </label>
                  <Input
                    type="number"
                    value={localConfig.communicationTimeout || 30}
                    onChange={(e) => handleConfigChange('communicationTimeout', parseInt(e.target.value))}
                    min="10"
                    max="300"
                    className="text-sm"
                  />
                  <p className="text-xs text-text-tertiary mt-1">
                    Agent communication timeout
                  </p>
                </div>
              </div>
            </div>
          </div>
        )}

        {/* MCP Profile Assignment */}
        <div className="space-y-4">
          <h3 className="text-lg font-semibold text-text-primary flex items-center space-x-2">
            <Database className="w-5 h-5 text-blue-electric" />
            <span>MCP Tool Profiles</span>
          </h3>

          <p className="text-text-secondary text-sm">
            Assign MCP (Model Context Protocol) profiles to enable agents to use tools like web search and file writing.
            Each agent needs appropriate tool access to perform their assigned role.
          </p>

          <div className="space-y-4">
            {agentRoles.length === 0 ? (
              <div className="text-center py-8 text-text-tertiary border border-dashed border-gray-600/50 rounded-lg">
                Add agents in the previous step to assign MCP profiles.
              </div>
            ) : isLoadingMcpProfiles ? (
              <div className="text-center py-8 text-text-tertiary">
                Loading MCP profiles...
              </div>
            ) : isMcpProfilesError ? (
              <div className="text-center py-8 text-red-400">
                Unable to load MCP profiles. Check the backend API and try again.
              </div>
            ) : mcpProfiles.length === 0 ? (
              <div className="text-center py-8 text-text-tertiary border border-dashed border-gray-600/50 rounded-lg">
                No MCP profiles are available yet. Create one in the admin panel.
              </div>
            ) : (
              agentRoles.map((role) => {
                const assignedProfile = role.mcpProfileId
                  ? mcpProfiles.find(profile => profile.profile_id === role.mcpProfileId)
                  : undefined;

                return (
                  <div key={role.id} className="border border-gray-600/30 rounded-lg p-4">
                    <div className="flex items-center justify-between mb-4">
                      <div>
                        <h4 className="font-semibold text-text-primary">{role.agentName}</h4>
                        <p className="text-sm text-text-tertiary">{role.role}</p>
                      </div>

                      {/* MCP Profile Status Indicator */}
                      <div className="flex items-center space-x-2">
                        {assignedProfile ? (
                          <CheckCircle className="w-5 h-5 text-green-400" />
                        ) : (
                          <AlertTriangle className="w-5 h-5 text-yellow-400" />
                        )}
                      </div>
                    </div>

                    {/* MCP Profile Selection */}
                    <div className="grid grid-cols-1 md:grid-cols-3 gap-3">
                      {mcpProfiles.map((profile) => {
                        const isSelected = role.mcpProfileId === profile.profile_id;

                        return (
                          <button
                            key={profile.profile_id}
                            onClick={() => handleMCPProfileAssign(role.id, profile.profile_id)}
                            className={`
                              text-left p-3 rounded-lg border transition-all
                              ${isSelected
                                ? 'bg-blue-electric/10 border-blue-electric/50 ring-1 ring-blue-electric/20'
                                : 'bg-navy-medium/30 border-gray-600/30 hover:border-blue-electric/30'
                              }
                            `}
                          >
                            <div className="flex items-center justify-between mb-2">
                              <div className="flex items-center space-x-2">
                                <Shield className="w-4 h-4 text-blue-electric" />
                                <span className="font-medium text-text-primary text-sm">{profile.name}</span>
                              </div>
                              <span className="text-[10px] uppercase tracking-wide text-text-tertiary bg-gray-700/40 px-2 py-0.5 rounded">
                                {profile.category}
                              </span>
                            </div>
                            {profile.description && (
                              <p className="text-xs text-text-secondary mb-2 line-clamp-3">{profile.description}</p>
                            )}
                            <div className="flex flex-wrap gap-1">
                              {profile.tools_config.map((tool) => (
                                <span key={tool.tool_name} className="text-xs bg-gray-700/50 text-text-tertiary px-1.5 py-0.5 rounded">
                                  {tool.tool_name.replace('enhanced_', '')}
                                </span>
                              ))}
                            </div>
                          </button>
                        );
                      })}
                    </div>

                    {/* Show selected profile details */}
                    {assignedProfile && (
                      <div className="mt-3 p-3 bg-blue-electric/5 border border-blue-electric/20 rounded">
                        <p className="text-xs text-blue-300">
                          ✓ Profile assigned: {assignedProfile.name}
                        </p>
                      </div>
                    )}
                  </div>
                );
              })
            )}
          </div>
        </div>

        {/* Storage Configuration */}
        <div className="space-y-4">
          <h3 className="text-lg font-semibold text-text-primary flex items-center space-x-2">
            <Database className="w-5 h-5 text-orange-400" />
            <span>Data Storage</span>
          </h3>

          <p className="text-text-secondary text-sm">
            Configure how team outputs and intermediate results are stored and retrieved
          </p>

          <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
            {STORAGE_OPTIONS.map((storage) => (
              <button
                key={storage.id}
                onClick={() => handleStorageSelect(storage)}
                className={`
                  text-left p-4 rounded-lg border-2 transition-all
                  ${localConfig.storageConfig?.type === storage.id
                    ? 'bg-orange-500/10 border-orange-500/50 ring-2 ring-orange-500/20'
                    : 'bg-navy-medium/50 border-gray-600/30 hover:border-orange-500/30 hover:bg-orange-500/5'
                  }
                `}
              >
                <div className="flex items-center space-x-2 mb-2">
                  <div className="text-orange-400">
                    {storage.icon}
                  </div>
                  <h4 className="font-medium text-text-primary">{storage.name}</h4>
                </div>
                <p className="text-sm text-text-secondary mb-3">{storage.description}</p>
                <div className="space-y-1 text-xs">
                  <div className="flex justify-between">
                    <span className="text-text-tertiary">Retention:</span>
                    <span className="text-text-primary">{storage.retention}</span>
                  </div>
                  <div className="flex justify-between">
                    <span className="text-text-tertiary">Searchable:</span>
                    <span className={storage.searchable ? 'text-green-400' : 'text-gray-400'}>
                      {storage.searchable ? 'Yes' : 'No'}
                    </span>
                  </div>
                </div>
              </button>
            ))}
          </div>
        </div>

        {/* Configuration Summary */}
        {localConfig.selectedPattern && localConfig.storageConfig?.type && (
          <div className="bg-green-500/10 border border-green-500/30 rounded-lg p-5">
            <h3 className="font-semibold text-text-primary mb-4 flex items-center space-x-2">
              <CheckCircle className="w-4 h-4 text-green-400" />
              <span>Data Flow Configuration Summary</span>
            </h3>

            <div className="grid grid-cols-1 md:grid-cols-2 gap-4 text-sm">
              <div className="space-y-2">
                <div className="flex justify-between">
                  <span className="text-text-tertiary">Flow Pattern:</span>
                  <span className="text-text-primary font-medium">
                    {localConfig.selectedPattern.name}
                  </span>
                </div>
                <div className="flex justify-between">
                  <span className="text-text-tertiary">Storage Type:</span>
                  <span className="text-text-primary font-medium">
                    {STORAGE_OPTIONS.find(s => s.id === localConfig.storageConfig.type)?.name}
                  </span>
                </div>
              </div>

              <div className="space-y-2">
                <div className="flex justify-between">
                  <span className="text-text-tertiary">Agents with MCP:</span>
                  <span className="text-text-primary font-medium">
                    {assignedAgentCount}/{agentRoles.length}
                  </span>
                </div>
                <div className="flex justify-between">
                  <span className="text-text-tertiary">Communication Timeout:</span>
                  <span className="text-text-primary font-medium">
                    {localConfig.communicationTimeout || 30}s
                  </span>
                </div>
              </div>
            </div>
          </div>
        )}
      </div>

      {/* Footer Actions */}
      <div className="border-t border-gray-700 p-6">
        <div className="flex justify-between items-center">
          <div className="text-sm text-text-tertiary">
            {hasUnsavedChanges && (
              <span className="text-yellow-400">• Unsaved changes</span>
            )}
          </div>

          <Button
            onClick={handleNext}
            disabled={!canProceed}
            size="lg"
            className="px-8 py-3 font-semibold"
          >
            Continue to Executive Brief →
          </Button>
        </div>
      </div>
    </div>
  );
};
