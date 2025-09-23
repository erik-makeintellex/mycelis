/**
 * DeployStep - Final step (6 of 6) of team building wizard
 *
 * Team deployment and testing capabilities:
 * - Final configuration review and validation
 * - Team deployment options and environments
 * - Test case creation and execution
 * - Performance monitoring setup
 * - Success metrics and KPI tracking
 * - Team activation and launch
 */

import React, { useEffect, useState } from 'react';
import { Rocket, CheckCircle, AlertTriangle, Play, Settings, Monitor, Target, Users, Clock, Download } from 'lucide-react';
import {
  useStepContext,
  useTeamContext,
  useWorkflowContext,
  useAgentRoleContext,
  useDataFlowContext,
  useExecutiveContext,
  useValidationContext
} from '../../../contexts/TeamBuilderWorkflow';
import { Button } from '../../ui/Button';
import { Input } from '../../ui/Input';
import { Textarea } from '../../ui/Textarea';

interface DeploymentEnvironment {
  id: string;
  name: string;
  description: string;
  icon: React.ReactNode;
  requirements: string[];
  recommended: boolean;
}

interface TestCase {
  id: string;
  name: string;
  description: string;
  inputData: string;
  expectedOutcome: string;
  priority: 'high' | 'medium' | 'low';
  automated: boolean;
}

interface ValidationResult {
  category: string;
  status: 'passed' | 'warning' | 'error';
  message: string;
  details?: string;
}

const DEPLOYMENT_ENVIRONMENTS: DeploymentEnvironment[] = [
  {
    id: 'development',
    name: 'Development Environment',
    description: 'Safe testing environment with full debugging capabilities',
    icon: <Settings className="w-5 h-5" />,
    requirements: ['Development database', 'Debug logging', 'Local NATS server'],
    recommended: true
  },
  {
    id: 'staging',
    name: 'Staging Environment',
    description: 'Production-like environment for final testing and validation',
    icon: <Monitor className="w-5 h-5" />,
    requirements: ['Staging database', 'Production NATS cluster', 'Load testing'],
    recommended: false
  },
  {
    id: 'production',
    name: 'Production Environment',
    description: 'Live production environment with full monitoring and alerts',
    icon: <Rocket className="w-5 h-5" />,
    requirements: ['Production database', 'High availability NATS', 'Monitoring stack'],
    recommended: false
  }
];

export const DeployStep: React.FC = () => {
  const { markStepComplete } = useStepContext();
  const { teamBasics } = useTeamContext();
  const { workflowConfig } = useWorkflowContext();
  const { agentRoles } = useAgentRoleContext();
  const { dataFlowConfig } = useDataFlowContext();
  const { executiveConfig } = useExecutiveContext();
  const { validateAllSteps } = useValidationContext();

  // Local state for deployment configuration
  const [selectedEnvironment, setSelectedEnvironment] = useState<DeploymentEnvironment | null>(null);
  const [testCases, setTestCases] = useState<TestCase[]>([]);
  const [deploymentNotes, setDeploymentNotes] = useState('');
  const [validationResults, setValidationResults] = useState<ValidationResult[]>([]);
  const [isDeploying, setIsDeploying] = useState(false);
  const [deploymentSuccess, setDeploymentSuccess] = useState(false);

  // Auto-generate test cases based on team configuration
  useEffect(() => {
    const autoTestCases: TestCase[] = [
      {
        id: 'basic_workflow',
        name: 'Basic Workflow Test',
        description: `Test the ${workflowConfig.type?.replace('_', ' ')} workflow with sample data`,
        inputData: 'Sample task input matching team mission',
        expectedOutcome: 'Successful task completion with proper output format',
        priority: 'high',
        automated: true
      },
      {
        id: 'agent_communication',
        name: 'Agent Communication Test',
        description: 'Verify all agents can communicate via NATS channels',
        inputData: 'Simple ping/pong messages between agents',
        expectedOutcome: 'All agents respond within timeout period',
        priority: 'high',
        automated: true
      },
      {
        id: 'tool_execution',
        name: 'MCP Tool Execution Test',
        description: 'Test assigned MCP tools work correctly with constraints',
        inputData: 'Sample tool requests within safety constraints',
        expectedOutcome: 'Tools execute successfully with proper output format',
        priority: 'medium',
        automated: true
      }
    ];

    if (executiveConfig.selectedTemplate) {
      autoTestCases.push({
        id: 'executive_reporting',
        name: 'Executive Reporting Test',
        description: 'Test executive brief generation and delivery',
        inputData: 'Complete team workflow output',
        expectedOutcome: `${executiveConfig.selectedTemplate.name} generated and delivered to stakeholders`,
        priority: 'medium',
        automated: false
      });
    }

    setTestCases(autoTestCases);
  }, [workflowConfig, executiveConfig]);

  // Comprehensive validation of all steps
  useEffect(() => {
    const results: ValidationResult[] = [];

    // Team Basics validation
    if (!teamBasics.name || !teamBasics.mission) {
      results.push({
        category: 'Team Basics',
        status: 'error',
        message: 'Missing required team information',
        details: 'Team name and mission are required'
      });
    } else {
      results.push({
        category: 'Team Basics',
        status: 'passed',
        message: 'Team information complete'
      });
    }

    // Workflow validation
    if (!workflowConfig.type) {
      results.push({
        category: 'Workflow',
        status: 'error',
        message: 'Workflow type not selected'
      });
    } else {
      results.push({
        category: 'Workflow',
        status: 'passed',
        message: `${workflowConfig.type.replace('_', ' ')} workflow configured`
      });
    }

    // Agent Assignment validation
    if (agentRoles.length === 0) {
      results.push({
        category: 'Agents',
        status: 'error',
        message: 'No agents assigned to team'
      });
    } else if (agentRoles.length > teamBasics.maxSize) {
      results.push({
        category: 'Agents',
        status: 'warning',
        message: `${agentRoles.length} agents exceeds max team size of ${teamBasics.maxSize}`
      });
    } else {
      results.push({
        category: 'Agents',
        status: 'passed',
        message: `${agentRoles.length} agents configured`
      });
    }

    // Data Flow validation
    if (!dataFlowConfig.selectedPattern) {
      results.push({
        category: 'Data Flow',
        status: 'error',
        message: 'Data flow pattern not configured'
      });
    } else {
      results.push({
        category: 'Data Flow',
        status: 'passed',
        message: `${dataFlowConfig.selectedPattern.name} configured`
      });
    }

    // Executive Integration validation
    if (!executiveConfig.selectedTemplate) {
      results.push({
        category: 'Executive Brief',
        status: 'warning',
        message: 'Executive reporting not configured'
      });
    } else {
      results.push({
        category: 'Executive Brief',
        status: 'passed',
        message: `${executiveConfig.selectedTemplate.name} configured`
      });
    }

    setValidationResults(results);
  }, [teamBasics, workflowConfig, agentRoles, dataFlowConfig, executiveConfig]);

  const handleEnvironmentSelect = (environment: DeploymentEnvironment) => {
    setSelectedEnvironment(environment);
  };

  const handleTestCaseUpdate = (index: number, field: keyof TestCase, value: any) => {
    const updatedTestCases = [...testCases];
    updatedTestCases[index] = { ...updatedTestCases[index], [field]: value };
    setTestCases(updatedTestCases);
  };

  const handleAddTestCase = () => {
    const newTestCase: TestCase = {
      id: `custom_test_${Date.now()}`,
      name: '',
      description: '',
      inputData: '',
      expectedOutcome: '',
      priority: 'medium',
      automated: false
    };
    setTestCases([...testCases, newTestCase]);
  };

  const handleRemoveTestCase = (index: number) => {
    setTestCases(testCases.filter((_, i) => i !== index));
  };

  const handleDeploy = async () => {
    if (!selectedEnvironment) return;

    setIsDeploying(true);

    try {
      // Simulate deployment process
      await new Promise(resolve => setTimeout(resolve, 3000));

      // Mark step as complete
      markStepComplete('deploy');
      setDeploymentSuccess(true);
    } catch (error) {
      console.error('Deployment failed:', error);
    } finally {
      setIsDeploying(false);
    }
  };

  const hasErrors = validationResults.some(result => result.status === 'error');
  const hasWarnings = validationResults.some(result => result.status === 'warning');
  const canDeploy = !hasErrors && selectedEnvironment && !isDeploying;

  if (deploymentSuccess) {
    return (
      <div className="h-full flex items-center justify-center">
        <div className="text-center max-w-md">
          <div className="w-20 h-20 bg-green-500/20 rounded-full flex items-center justify-center mx-auto mb-6">
            <CheckCircle className="w-10 h-10 text-green-400" />
          </div>
          <h2 className="text-3xl font-bold text-text-primary mb-4">Team Deployed Successfully!</h2>
          <p className="text-text-secondary mb-6">
            Your team "{teamBasics.name}" has been deployed to {selectedEnvironment?.name} and is ready to start working.
          </p>
          <div className="space-y-2 text-sm">
            <p className="text-text-tertiary">
              <strong>Team Size:</strong> {agentRoles.length} agents
            </p>
            <p className="text-text-tertiary">
              <strong>Workflow:</strong> {workflowConfig.type?.replace('_', ' ')}
            </p>
            <p className="text-text-tertiary">
              <strong>Environment:</strong> {selectedEnvironment?.name}
            </p>
          </div>
          <div className="mt-8 space-x-3">
            <Button size="lg" className="px-8">
              View Team Dashboard
            </Button>
            <Button variant="outline" size="lg">
              Create Another Team
            </Button>
          </div>
        </div>
      </div>
    );
  }

  return (
    <div className="h-full flex flex-col">
      {/* Header */}
      <div className="bg-navy-medium border-b border-gray-700 p-6">
        <div className="flex items-center space-x-3 mb-4">
          <div className="p-2 bg-green-500/20 rounded-lg">
            <Rocket className="w-6 h-6 text-green-400" />
          </div>
          <div>
            <h2 className="text-2xl font-bold text-text-primary">Deploy & Test</h2>
            <p className="text-text-secondary">Review configuration and deploy your team</p>
          </div>
        </div>

        {/* Progress indicator */}
        <div className="flex items-center space-x-2 text-sm text-text-tertiary">
          <span>Step 6 of 6</span>
          <span>•</span>
          <span className={canDeploy ? 'text-green-400' : hasErrors ? 'text-red-400' : 'text-yellow-400'}>
            {hasErrors ? 'Fix errors to continue' : canDeploy ? 'Ready to deploy' : 'Review configuration'}
          </span>
        </div>
      </div>

      {/* Form Content */}
      <div className="flex-1 overflow-y-auto p-6 space-y-8">

        {/* Configuration Validation */}
        <div className="space-y-4">
          <h3 className="text-lg font-semibold text-text-primary flex items-center space-x-2">
            <CheckCircle className="w-5 h-5 text-blue-electric" />
            <span>Configuration Validation</span>
          </h3>

          <div className="space-y-3">
            {validationResults.map((result, index) => (
              <div
                key={index}
                className={`p-4 rounded-lg border flex items-start space-x-3 ${
                  result.status === 'passed' ? 'bg-green-500/10 border-green-500/30' :
                  result.status === 'warning' ? 'bg-yellow-500/10 border-yellow-500/30' :
                  'bg-red-500/10 border-red-500/30'
                }`}
              >
                <div className="flex-shrink-0 mt-0.5">
                  {result.status === 'passed' ? (
                    <CheckCircle className="w-5 h-5 text-green-400" />
                  ) : result.status === 'warning' ? (
                    <AlertTriangle className="w-5 h-5 text-yellow-400" />
                  ) : (
                    <AlertTriangle className="w-5 h-5 text-red-400" />
                  )}
                </div>
                <div>
                  <div className="flex items-center space-x-2 mb-1">
                    <span className="font-medium text-text-primary">{result.category}</span>
                    <span className={`text-xs px-2 py-0.5 rounded ${
                      result.status === 'passed' ? 'bg-green-500/20 text-green-400' :
                      result.status === 'warning' ? 'bg-yellow-500/20 text-yellow-400' :
                      'bg-red-500/20 text-red-400'
                    }`}>
                      {result.status}
                    </span>
                  </div>
                  <p className="text-sm text-text-secondary">{result.message}</p>
                  {result.details && (
                    <p className="text-xs text-text-tertiary mt-1">{result.details}</p>
                  )}
                </div>
              </div>
            ))}
          </div>
        </div>

        {/* Deployment Environment Selection */}
        {!hasErrors && (
          <div className="space-y-4">
            <h3 className="text-lg font-semibold text-text-primary flex items-center space-x-2">
              <Monitor className="w-5 h-5 text-purple-400" />
              <span>Deployment Environment</span>
            </h3>

            <p className="text-text-secondary text-sm">
              Choose the environment where your team will be deployed
            </p>

            <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
              {DEPLOYMENT_ENVIRONMENTS.map((env) => (
                <button
                  key={env.id}
                  onClick={() => handleEnvironmentSelect(env)}
                  className={`
                    text-left p-4 rounded-lg border-2 transition-all relative
                    ${selectedEnvironment?.id === env.id
                      ? 'bg-purple-500/10 border-purple-500/50 ring-2 ring-purple-500/20'
                      : 'bg-navy-medium/50 border-gray-600/30 hover:border-purple-500/30 hover:bg-purple-500/5'
                    }
                  `}
                >
                  {env.recommended && (
                    <div className="absolute top-2 right-2">
                      <span className="text-xs bg-blue-electric text-navy-deep px-2 py-0.5 rounded font-medium">
                        Recommended
                      </span>
                    </div>
                  )}

                  <div className="flex items-center space-x-2 mb-2">
                    <div className="text-purple-400">
                      {env.icon}
                    </div>
                    <h4 className="font-medium text-text-primary">{env.name}</h4>
                  </div>

                  <p className="text-sm text-text-secondary mb-3">{env.description}</p>

                  <div className="space-y-1">
                    <span className="text-xs font-medium text-text-tertiary">Requirements:</span>
                    {env.requirements.slice(0, 2).map((req, index) => (
                      <div key={index} className="text-xs text-text-tertiary">
                        • {req}
                      </div>
                    ))}
                    {env.requirements.length > 2 && (
                      <div className="text-xs text-text-tertiary">
                        • +{env.requirements.length - 2} more
                      </div>
                    )}
                  </div>
                </button>
              ))}
            </div>
          </div>
        )}

        {/* Test Cases */}
        {selectedEnvironment && (
          <div className="space-y-4">
            <div className="flex items-center justify-between">
              <h3 className="text-lg font-semibold text-text-primary flex items-center space-x-2">
                <Play className="w-5 h-5 text-green-400" />
                <span>Test Cases</span>
              </h3>
              <Button
                onClick={handleAddTestCase}
                variant="outline"
                size="sm"
                className="flex items-center space-x-2"
              >
                <Play className="w-4 h-4" />
                <span>Add Test</span>
              </Button>
            </div>

            <p className="text-text-secondary text-sm">
              Define test cases to validate your team works correctly after deployment
            </p>

            <div className="space-y-4">
              {testCases.map((testCase, index) => (
                <div key={testCase.id} className="bg-navy-light/20 border border-gray-600/30 rounded-lg p-4">
                  <div className="grid grid-cols-1 md:grid-cols-2 gap-4 mb-3">
                    <div>
                      <label className="block text-sm font-medium text-text-secondary mb-2">
                        Test Name
                      </label>
                      <Input
                        type="text"
                        value={testCase.name}
                        onChange={(e) => handleTestCaseUpdate(index, 'name', e.target.value)}
                        placeholder="Test case name"
                        className="text-sm"
                      />
                    </div>
                    <div>
                      <label className="block text-sm font-medium text-text-secondary mb-2">
                        Priority
                      </label>
                      <select
                        value={testCase.priority}
                        onChange={(e) => handleTestCaseUpdate(index, 'priority', e.target.value)}
                        className="w-full p-2 bg-navy-medium border border-gray-600 rounded text-sm text-text-primary"
                      >
                        <option value="high">High</option>
                        <option value="medium">Medium</option>
                        <option value="low">Low</option>
                      </select>
                    </div>
                  </div>

                  <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                    <div>
                      <label className="block text-sm font-medium text-text-secondary mb-2">
                        Input Data
                      </label>
                      <Textarea
                        value={testCase.inputData}
                        onChange={(e) => handleTestCaseUpdate(index, 'inputData', e.target.value)}
                        placeholder="Describe the test input..."
                        rows={3}
                        className="text-sm resize-none"
                      />
                    </div>
                    <div>
                      <label className="block text-sm font-medium text-text-secondary mb-2">
                        Expected Outcome
                      </label>
                      <Textarea
                        value={testCase.expectedOutcome}
                        onChange={(e) => handleTestCaseUpdate(index, 'expectedOutcome', e.target.value)}
                        placeholder="Describe expected results..."
                        rows={3}
                        className="text-sm resize-none"
                      />
                    </div>
                  </div>

                  <div className="flex items-center justify-between mt-3">
                    <div className="flex items-center space-x-4">
                      <label className="flex items-center space-x-2 text-sm">
                        <input
                          type="checkbox"
                          checked={testCase.automated}
                          onChange={(e) => handleTestCaseUpdate(index, 'automated', e.target.checked)}
                          className="rounded"
                        />
                        <span className="text-text-secondary">Automated test</span>
                      </label>
                    </div>
                    {index >= 3 && ( // Only allow removing custom test cases
                      <button
                        onClick={() => handleRemoveTestCase(index)}
                        className="text-red-400 hover:text-red-300 text-sm"
                      >
                        Remove
                      </button>
                    )}
                  </div>
                </div>
              ))}
            </div>
          </div>
        )}

        {/* Deployment Notes */}
        {selectedEnvironment && (
          <div className="space-y-3">
            <h4 className="font-medium text-text-primary flex items-center space-x-2">
              <Target className="w-4 h-4 text-orange-400" />
              <span>Deployment Notes</span>
            </h4>

            <Textarea
              value={deploymentNotes}
              onChange={(e) => setDeploymentNotes(e.target.value)}
              placeholder="Add any special deployment instructions, monitoring requirements, or post-deployment verification steps..."
              rows={3}
              maxLength={500}
              className="text-sm resize-none"
            />

            <div className="flex justify-between items-center">
              <p className="text-xs text-text-tertiary">
                Notes will be included in deployment documentation
              </p>
              <span className="text-xs text-text-tertiary">
                {deploymentNotes.length}/500
              </span>
            </div>
          </div>
        )}

        {/* Final Configuration Summary */}
        {selectedEnvironment && (
          <div className="bg-green-500/10 border border-green-500/30 rounded-lg p-5">
            <h3 className="font-semibold text-text-primary mb-4 flex items-center space-x-2">
              <Rocket className="w-4 h-4 text-green-400" />
              <span>Ready for Deployment</span>
            </h3>

            <div className="grid grid-cols-1 md:grid-cols-2 gap-4 text-sm">
              <div className="space-y-2">
                <div className="flex justify-between">
                  <span className="text-text-tertiary">Team Name:</span>
                  <span className="text-text-primary font-medium">{teamBasics.name}</span>
                </div>
                <div className="flex justify-between">
                  <span className="text-text-tertiary">Agent Count:</span>
                  <span className="text-text-primary font-medium">{agentRoles.length}</span>
                </div>
                <div className="flex justify-between">
                  <span className="text-text-tertiary">Workflow:</span>
                  <span className="text-text-primary font-medium">
                    {workflowConfig.type?.replace('_', ' ')}
                  </span>
                </div>
              </div>

              <div className="space-y-2">
                <div className="flex justify-between">
                  <span className="text-text-tertiary">Environment:</span>
                  <span className="text-text-primary font-medium">{selectedEnvironment.name}</span>
                </div>
                <div className="flex justify-between">
                  <span className="text-text-tertiary">Test Cases:</span>
                  <span className="text-text-primary font-medium">{testCases.length}</span>
                </div>
                <div className="flex justify-between">
                  <span className="text-text-tertiary">Validation:</span>
                  <span className="text-green-400 font-medium">✓ All Checks Passed</span>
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
            {hasErrors && (
              <span className="text-red-400">• Fix validation errors to continue</span>
            )}
            {hasWarnings && !hasErrors && (
              <span className="text-yellow-400">• Review warnings before deployment</span>
            )}
          </div>

          <div className="flex space-x-3">
            <Button
              variant="outline"
              className="px-6 py-3 flex items-center space-x-2"
            >
              <Download className="w-4 h-4" />
              <span>Export Config</span>
            </Button>

            <Button
              onClick={handleDeploy}
              disabled={!canDeploy}
              size="lg"
              className={`px-8 py-3 font-semibold flex items-center space-x-2 ${
                isDeploying ? 'bg-blue-600' : ''
              }`}
            >
              <Rocket className="w-4 h-4" />
              <span>{isDeploying ? 'Deploying...' : 'Deploy Team'}</span>
            </Button>
          </div>
        </div>
      </div>
    </div>
  );
};