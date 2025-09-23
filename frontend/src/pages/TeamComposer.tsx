/**
 * Team Composer - Context7 Wizard-Based Team Building Experience
 *
 * New Architecture:
 * - Left Panel (w-80): Wizard Navigation with step progress
 * - Center Panel (w-96): Context-sensitive interface for current step
 * - Right Panel (flex-1): Live preview and validation feedback
 *
 * Implements comprehensive team building workflow with:
 * - Team Basics definition
 * - Workflow type selection
 * - Agent role assignment
 * - Data flow configuration
 * - Executive brief integration
 * - Deployment and testing
 */

import React from 'react';
import { TeamBuilderWorkflowProvider, useStepContext, useTeamContext, useWorkflowContext, useAgentRoleContext } from '../contexts/TeamBuilderWorkflow';
import { WizardNavigation } from '../components/team-builder/WizardNavigation';
import { TeamBasicsStep } from '../components/team-builder/steps/TeamBasicsStep';
import { WorkflowTypeStep } from '../components/team-builder/steps/WorkflowTypeStep';
import { AgentAssignmentStep } from '../components/team-builder/steps/AgentAssignmentStep';
import { DataFlowStep } from '../components/team-builder/steps/DataFlowStep';
import { ExecutiveIntegrationStep } from '../components/team-builder/steps/ExecutiveIntegrationStep';

// Step components (to be implemented)

// DataFlowStep is now imported from external component

// ExecutiveIntegrationStep is now imported from external component

const DeployStep: React.FC = () => (
  <div className="h-full flex items-center justify-center">
    <div className="text-center">
      <h2 className="text-2xl font-bold text-text-primary mb-4">Deploy & Test</h2>
      <p className="text-text-secondary">This step will be implemented next</p>
    </div>
  </div>
);

// Live Preview Panel Component
const LivePreviewPanel: React.FC = () => {
  const { teamBasics } = useTeamContext();
  const { workflowConfig } = useWorkflowContext();
  const { agentRoles } = useAgentRoleContext();
  const { currentStep, completedSteps, getStepProgress } = useStepContext();

  return (
    <div className="h-full bg-navy-medium border-l border-gray-700 flex flex-col">
      {/* Header */}
      <div className="px-8 py-6 border-b border-gray-700">
        <h3 className="text-xl font-bold text-text-primary mb-2">Live Preview</h3>
        <p className="text-text-secondary text-sm">
          See your team configuration as you build it
        </p>

        {/* Progress Bar */}
        <div className="mt-4">
          <div className="flex justify-between items-center mb-2">
            <span className="text-sm text-text-tertiary">Overall Progress</span>
            <span className="text-sm font-medium text-blue-electric">
              {Math.round(getStepProgress())}%
            </span>
          </div>
          <div className="w-full bg-gray-700 rounded-full h-2">
            <div
              className="h-full bg-gradient-to-r from-blue-electric to-purple-500 rounded-full transition-all duration-500"
              style={{ width: `${getStepProgress()}%` }}
            />
          </div>
        </div>
      </div>

      {/* Preview Content */}
      <div className="flex-1 p-6 overflow-y-auto space-y-6">
        {/* Team Overview Card */}
        <div className="bg-navy-light/20 border border-gray-600/30 rounded-lg p-5">
          <h4 className="font-semibold text-text-primary mb-4 flex items-center space-x-2">
            <div className="w-2 h-2 bg-blue-electric rounded-full"></div>
            <span>Team Overview</span>
          </h4>

          <div className="space-y-3 text-sm">
            <div className="flex justify-between">
              <span className="text-text-tertiary">Name:</span>
              <span className="text-text-primary font-medium">
                {teamBasics.name || 'Not specified'}
              </span>
            </div>

            <div className="flex justify-between">
              <span className="text-text-tertiary">Max Size:</span>
              <span className="text-text-primary font-medium">
                {teamBasics.maxSize} agents
              </span>
            </div>

            <div className="flex justify-between">
              <span className="text-text-tertiary">Mission:</span>
              <span className={`font-medium ${teamBasics.mission ? 'text-green-400' : 'text-yellow-400'}`}>
                {teamBasics.mission ? '✓ Defined' : '⚠ Required'}
              </span>
            </div>
          </div>
        </div>

        {/* Current Step Indicator */}
        <div className="bg-blue-electric/10 border border-blue-electric/30 rounded-lg p-4">
          <div className="flex items-center space-x-3">
            <div className="w-3 h-3 bg-blue-electric rounded-full animate-pulse"></div>
            <div>
              <div className="font-medium text-blue-electric">Currently Building</div>
              <div className="text-sm text-text-secondary capitalize">
                {currentStep.replace('_', ' ')} Configuration
              </div>
            </div>
          </div>
        </div>

        {/* Completed Steps */}
        {completedSteps.size > 0 && (
          <div className="bg-green-500/10 border border-green-500/30 rounded-lg p-4">
            <h5 className="font-medium text-green-400 mb-3">Completed Steps</h5>
            <div className="space-y-2">
              {Array.from(completedSteps).map(step => (
                <div key={step} className="flex items-center space-x-2 text-sm">
                  <div className="w-2 h-2 bg-green-400 rounded-full"></div>
                  <span className="text-text-secondary capitalize">
                    {step.replace('_', ' ')}
                  </span>
                </div>
              ))}
            </div>
          </div>
        )}

        {/* Workflow Configuration Preview */}
        {workflowConfig.type && (
          <div className="bg-purple-500/10 border border-purple-500/30 rounded-lg p-4">
            <h5 className="font-medium text-purple-400 mb-3">Workflow Configuration</h5>
            <div className="space-y-3 text-sm">
              <div className="flex justify-between">
                <span className="text-text-tertiary">Type:</span>
                <span className="text-text-primary font-medium capitalize">
                  {workflowConfig.type.replace('_', ' ')}
                </span>
              </div>

              <div className="flex justify-between">
                <span className="text-text-tertiary">Output Mode:</span>
                <span className="text-text-primary font-medium">
                  {workflowConfig.outputMode === 'feed_sequential' && 'Sequential Processing'}
                  {workflowConfig.outputMode === 'all_to_user' && 'All to User'}
                  {workflowConfig.outputMode === 'hybrid' && 'Hybrid Mode'}
                </span>
              </div>

              <div className="flex justify-between">
                <span className="text-text-tertiary">NATS Channel:</span>
                <span className="text-text-primary font-medium text-xs">
                  {workflowConfig.natsChannelPrefix || 'Not configured'}
                </span>
              </div>

              {workflowConfig.description && (
                <div>
                  <span className="text-text-tertiary font-medium block mb-1">Description:</span>
                  <p className="text-text-tertiary text-xs leading-relaxed">
                    {workflowConfig.description}
                  </p>
                </div>
              )}
            </div>
          </div>
        )}

        {/* Agent Roles Preview */}
        {agentRoles.length > 0 && (
          <div className="bg-green-500/10 border border-green-500/30 rounded-lg p-4">
            <h5 className="font-medium text-green-400 mb-3">Team Members ({agentRoles.length})</h5>
            <div className="space-y-2">
              {agentRoles.map((role, index) => (
                <div key={role.id} className="flex items-center justify-between text-sm">
                  <div className="flex items-center space-x-2">
                    <div className="w-6 h-6 bg-green-500 rounded text-white text-xs flex items-center justify-center font-bold">
                      {index + 1}
                    </div>
                    <span className="text-text-primary font-medium truncate">
                      {role.agentName}
                    </span>
                  </div>
                  <span className="text-text-tertiary text-xs">
                    {role.role}
                  </span>
                </div>
              ))}
            </div>
          </div>
        )}

        {/* Team Configuration Preview */}
        {teamBasics.name && teamBasics.mission && (
          <div className="border border-gray-600/30 rounded-lg p-4">
            <h5 className="font-medium text-text-primary mb-3">Configuration Summary</h5>
            <div className="text-sm text-text-secondary space-y-2">
              <div>
                <span className="font-medium">Description:</span>
                <p className="mt-1 text-text-tertiary leading-relaxed">
                  {teamBasics.description || 'No description provided'}
                </p>
              </div>
              <div>
                <span className="font-medium">Mission:</span>
                <p className="mt-1 text-text-tertiary leading-relaxed">
                  {teamBasics.mission}
                </p>
              </div>
            </div>
          </div>
        )}
      </div>
    </div>
  );
};

// Main step content renderer
const StepContent: React.FC = () => {
  const { currentStep } = useStepContext();

  switch (currentStep) {
    case 'basics':
      return <TeamBasicsStep />;
    case 'workflow':
      return <WorkflowTypeStep />;
    case 'agents':
      return <AgentAssignmentStep />;
    case 'dataflow':
      return <DataFlowStep />;
    case 'executive':
      return <ExecutiveIntegrationStep />;
    case 'deploy':
      return <DeployStep />;
    default:
      return <TeamBasicsStep />;
  }
};

// Team Composer Content with Context7
const TeamComposerContent: React.FC = () => {
  const handleTeamCreate = async (teamData: any) => {
    console.log('Creating team:', teamData);
    // TODO: Integrate with backend API
  };

  const handleTeamUpdate = async (teamId: string, teamData: any) => {
    console.log('Updating team:', { teamId, teamData });
    // TODO: Integrate with backend API
  };

  return (
    <div
      className="flex bg-navy-deep"
      style={{
        position: 'fixed',
        top: 0,
        left: '280px', // Account for sidebar width
        right: 0,
        bottom: 0,
        zIndex: 10,
        height: '100vh',
        width: 'calc(100vw - 280px)',
        display: 'flex',
        flexDirection: 'row'
      }}
    >
      {/* Left Panel: Wizard Navigation (25% of available space, min 300px) */}
      <div
        className="bg-navy-deep border-r border-gray-700 flex-shrink-0"
        style={{
          width: 'max(300px, 25%)',
          height: '100%',
          maxWidth: '400px'
        }}
      >
        <WizardNavigation className="h-full" />
      </div>

      {/* Center Panel: Current Step Interface (45% of available space) */}
      <div
        className="bg-navy-medium border-r border-gray-700 flex flex-col flex-shrink-0"
        style={{
          width: '45%',
          height: '100%',
          minWidth: '500px'
        }}
      >
        <div className="h-full">
          <StepContent />
        </div>
      </div>

      {/* Right Panel: Live Preview (remaining 30%) */}
      <div
        className="bg-navy-light flex-1"
        style={{
          height: '100%',
          minWidth: '350px'
        }}
      >
        <LivePreviewPanel />
      </div>
    </div>
  );
};

export const TeamComposer: React.FC = () => {
  return (
    <TeamBuilderWorkflowProvider
      onTeamCreate={async (teamData) => {
        console.log('Team creation requested:', teamData);
        // TODO: Integrate with backend API
      }}
      onTeamUpdate={async (teamId, teamData) => {
        console.log('Team update requested:', { teamId, teamData });
        // TODO: Integrate with backend API
      }}
    >
      <TeamComposerContent />
    </TeamBuilderWorkflowProvider>
  );
};