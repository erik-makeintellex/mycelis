/**
 * WorkflowTypeStep - Step 2 of team building wizard
 *
 * Allows users to select workflow type with visual templates:
 * - Sequential: Agents work in sequence, passing outputs to next agent
 * - Parallel: All agents work simultaneously on different aspects
 * - Hub: One central agent coordinates with multiple specialists
 * - Custom: User-defined workflow with custom connections
 *
 * Features:
 * - Visual workflow diagrams
 * - Clear descriptions and use cases
 * - NATS channel configuration preview
 * - Output mode selection (feed sequential vs all to user)
 */

import React, { useEffect, useState } from 'react';
import {
  ArrowRight,
  GitBranch,
  Network,
  Settings,
  ArrowDown,
  Users,
  Target,
  Zap
} from 'lucide-react';
import {
  useWorkflowContext,
  useStepContext,
  useValidationContext,
  type WorkflowType,
  type WorkflowConfiguration
} from '../../../contexts/TeamBuilderWorkflow';
import { Button } from '../../ui/Button';

interface WorkflowTemplate {
  type: WorkflowType;
  title: string;
  description: string;
  useCase: string;
  pros: string[];
  cons: string[];
  icon: React.ReactNode;
  diagram: React.ReactNode;
  outputModes: Array<{
    mode: 'feed_sequential' | 'all_to_user' | 'hybrid';
    label: string;
    description: string;
  }>;
}

const WORKFLOW_TEMPLATES: WorkflowTemplate[] = [
  {
    type: 'sequential',
    title: 'Sequential Workflow',
    description: 'Agents work in sequence, each building on the previous agent\'s output',
    useCase: 'Best for: Research → Analysis → Report writing, Data processing pipelines',
    pros: [
      'Clear information flow',
      'Each agent builds on previous work',
      'Efficient resource usage',
      'Predictable execution order'
    ],
    cons: [
      'Slower overall completion time',
      'Bottlenecks if one agent is slow',
      'Less parallelization'
    ],
    icon: <ArrowRight className="w-6 h-6" />,
    diagram: (
      <div className="flex items-center space-x-2 justify-center">
        <div className="w-12 h-8 bg-blue-500 rounded flex items-center justify-center text-white text-xs font-bold">A1</div>
        <ArrowRight className="w-4 h-4 text-gray-400" />
        <div className="w-12 h-8 bg-green-500 rounded flex items-center justify-center text-white text-xs font-bold">A2</div>
        <ArrowRight className="w-4 h-4 text-gray-400" />
        <div className="w-12 h-8 bg-purple-500 rounded flex items-center justify-center text-white text-xs font-bold">A3</div>
        <ArrowRight className="w-4 h-4 text-gray-400" />
        <div className="w-8 h-8 bg-gray-600 rounded-full flex items-center justify-center">
          <Users className="w-4 h-4 text-white" />
        </div>
      </div>
    ),
    outputModes: [
      {
        mode: 'feed_sequential',
        label: 'Sequential Processing',
        description: 'Each agent passes output to the next agent'
      },
      {
        mode: 'all_to_user',
        label: 'All Outputs to User',
        description: 'User receives output from each agent in the sequence'
      }
    ]
  },
  {
    type: 'parallel',
    title: 'Parallel Workflow',
    description: 'All agents work simultaneously on different aspects of the same task',
    useCase: 'Best for: Market research, Content creation, Multi-perspective analysis',
    pros: [
      'Fastest completion time',
      'Multiple perspectives',
      'Independent execution',
      'Fault tolerance'
    ],
    cons: [
      'Higher resource usage',
      'Potential output overlap',
      'Coordination complexity'
    ],
    icon: <GitBranch className="w-6 h-6" />,
    diagram: (
      <div className="flex flex-col items-center space-y-2">
        <div className="w-8 h-8 bg-gray-600 rounded-full flex items-center justify-center">
          <Target className="w-4 h-4 text-white" />
        </div>
        <div className="flex items-center space-x-6">
          <div className="flex flex-col items-center space-y-1">
            <ArrowDown className="w-3 h-3 text-gray-400" />
            <div className="w-12 h-8 bg-blue-500 rounded flex items-center justify-center text-white text-xs font-bold">A1</div>
          </div>
          <div className="flex flex-col items-center space-y-1">
            <ArrowDown className="w-3 h-3 text-gray-400" />
            <div className="w-12 h-8 bg-green-500 rounded flex items-center justify-center text-white text-xs font-bold">A2</div>
          </div>
          <div className="flex flex-col items-center space-y-1">
            <ArrowDown className="w-3 h-3 text-gray-400" />
            <div className="w-12 h-8 bg-purple-500 rounded flex items-center justify-center text-white text-xs font-bold">A3</div>
          </div>
        </div>
        <div className="flex items-center space-x-6">
          <ArrowDown className="w-3 h-3 text-gray-400" />
          <ArrowDown className="w-3 h-3 text-gray-400" />
          <ArrowDown className="w-3 h-3 text-gray-400" />
        </div>
        <div className="w-8 h-8 bg-gray-600 rounded-full flex items-center justify-center">
          <Users className="w-4 h-4 text-white" />
        </div>
      </div>
    ),
    outputModes: [
      {
        mode: 'all_to_user',
        label: 'All Outputs to User',
        description: 'User receives outputs from all agents simultaneously'
      }
    ]
  },
  {
    type: 'hub',
    title: 'Hub Workflow',
    description: 'One central coordinator agent manages and delegates to specialist agents',
    useCase: 'Best for: Complex projects, Executive briefings, Multi-domain tasks',
    pros: [
      'Central coordination',
      'Specialized expertise',
      'Flexible task distribution',
      'Quality control'
    ],
    cons: [
      'Central point of failure',
      'Coordinator complexity',
      'Additional communication overhead'
    ],
    icon: <Network className="w-6 h-6" />,
    diagram: (
      <div className="flex flex-col items-center space-y-3">
        <div className="w-14 h-10 bg-orange-500 rounded flex items-center justify-center text-white text-xs font-bold">LEAD</div>
        <div className="flex items-center space-x-8">
          <div className="flex flex-col items-center space-y-1">
            <div className="w-1 h-4 bg-gray-400"></div>
            <div className="w-12 h-8 bg-blue-500 rounded flex items-center justify-center text-white text-xs font-bold">A1</div>
          </div>
          <div className="flex flex-col items-center space-y-1">
            <div className="w-1 h-4 bg-gray-400"></div>
            <div className="w-12 h-8 bg-green-500 rounded flex items-center justify-center text-white text-xs font-bold">A2</div>
          </div>
          <div className="flex flex-col items-center space-y-1">
            <div className="w-1 h-4 bg-gray-400"></div>
            <div className="w-12 h-8 bg-purple-500 rounded flex items-center justify-center text-white text-xs font-bold">A3</div>
          </div>
        </div>
        <ArrowDown className="w-4 h-4 text-gray-400" />
        <div className="w-8 h-8 bg-gray-600 rounded-full flex items-center justify-center">
          <Users className="w-4 h-4 text-white" />
        </div>
      </div>
    ),
    outputModes: [
      {
        mode: 'hybrid',
        label: 'Coordinator Managed',
        description: 'Lead agent coordinates and delivers final output'
      },
      {
        mode: 'all_to_user',
        label: 'All Outputs to User',
        description: 'User receives outputs from coordinator and specialists'
      }
    ]
  },
  {
    type: 'custom',
    title: 'Custom Workflow',
    description: 'Define your own connections and information flow between agents',
    useCase: 'Best for: Unique workflows, Complex dependencies, Specialized processes',
    pros: [
      'Maximum flexibility',
      'Optimized for specific needs',
      'Custom data flow',
      'Unique coordination patterns'
    ],
    cons: [
      'Requires careful design',
      'More complex setup',
      'Potential for errors',
      'Harder to troubleshoot'
    ],
    icon: <Settings className="w-6 h-6" />,
    diagram: (
      <div className="flex flex-col items-center space-y-2">
        <div className="flex items-center space-x-4">
          <div className="w-12 h-8 bg-blue-500 rounded flex items-center justify-center text-white text-xs font-bold">A1</div>
          <div className="flex flex-col space-y-1">
            <div className="w-4 h-0.5 bg-gray-400"></div>
            <div className="w-4 h-0.5 bg-gray-400"></div>
          </div>
          <div className="w-12 h-8 bg-green-500 rounded flex items-center justify-center text-white text-xs font-bold">A2</div>
        </div>
        <div className="flex items-center justify-center space-x-2">
          <div className="w-0.5 h-4 bg-gray-400"></div>
          <div className="w-8 h-0.5 bg-gray-400"></div>
          <div className="w-0.5 h-4 bg-gray-400"></div>
        </div>
        <div className="flex items-center space-x-4">
          <div className="w-12 h-8 bg-purple-500 rounded flex items-center justify-center text-white text-xs font-bold">A3</div>
          <ArrowRight className="w-4 h-4 text-gray-400" />
          <div className="w-8 h-8 bg-gray-600 rounded-full flex items-center justify-center">
            <Users className="w-4 h-4 text-white" />
          </div>
        </div>
      </div>
    ),
    outputModes: [
      {
        mode: 'hybrid',
        label: 'Custom Routing',
        description: 'Define custom output routing in next step'
      }
    ]
  }
];

export const WorkflowTypeStep: React.FC = () => {
  const { workflowConfig, updateWorkflowConfig, getWorkflowTemplate } = useWorkflowContext();
  const { nextStep, previousStep, markStepComplete } = useStepContext();
  const { validateCurrentStep, isStepValid } = useValidationContext();

  // Local state for real-time updates
  const [selectedType, setSelectedType] = useState<WorkflowType>(workflowConfig.type || 'sequential');
  const [selectedOutputMode, setSelectedOutputMode] = useState(workflowConfig.outputMode || 'all_to_user');
  const [customDescription, setCustomDescription] = useState(workflowConfig.description || '');

  const selectedTemplate = WORKFLOW_TEMPLATES.find(t => t.type === selectedType);

  // Update context when selections change
  useEffect(() => {
    const template = getWorkflowTemplate(selectedType);
    updateWorkflowConfig({
      type: selectedType,
      outputMode: selectedOutputMode,
      description: customDescription || template.description || '',
      natsChannelPrefix: `${selectedType}_${Date.now().toString(36)}`
    });
  }, [selectedType, selectedOutputMode, customDescription, updateWorkflowConfig, getWorkflowTemplate]);

  const handleNext = () => {
    const errors = validateCurrentStep();
    if (errors.length === 0) {
      markStepComplete('workflow');
      nextStep();
    }
  };

  const canProceed = selectedType && selectedOutputMode;

  return (
    <div className="h-full flex flex-col">
      {/* Header */}
      <div className="bg-navy-medium border-b border-gray-700 p-6">
        <div className="flex items-center space-x-3 mb-4">
          <div className="p-2 bg-purple-500/20 rounded-lg">
            <GitBranch className="w-6 h-6 text-purple-400" />
          </div>
          <div>
            <h2 className="text-2xl font-bold text-text-primary">Workflow Type</h2>
            <p className="text-text-secondary">Choose how your agents will collaborate</p>
          </div>
        </div>

        {/* Progress indicator */}
        <div className="flex items-center space-x-2 text-sm text-text-tertiary">
          <span>Step 2 of 6</span>
          <span>•</span>
          <span className={canProceed ? 'text-green-400' : 'text-yellow-400'}>
            {canProceed ? 'Workflow type selected' : 'Choose a workflow type'}
          </span>
        </div>
      </div>

      {/* Workflow Templates Grid */}
      <div className="flex-1 overflow-y-auto p-6">
        <div className="grid grid-cols-1 gap-6">
          {WORKFLOW_TEMPLATES.map((template) => (
            <div
              key={template.type}
              className={`
                border-2 rounded-lg p-6 cursor-pointer transition-all duration-200
                ${selectedType === template.type
                  ? 'border-purple-500 bg-purple-500/10 ring-2 ring-purple-500/20'
                  : 'border-gray-600 hover:border-purple-400 hover:bg-purple-500/5'
                }
              `}
              onClick={() => setSelectedType(template.type)}
            >
              {/* Template Header */}
              <div className="flex items-start justify-between mb-4">
                <div className="flex items-center space-x-3">
                  <div className={`p-2 rounded-lg ${
                    selectedType === template.type ? 'bg-purple-500/20' : 'bg-gray-700'
                  }`}>
                    <div className={selectedType === template.type ? 'text-purple-400' : 'text-gray-400'}>
                      {template.icon}
                    </div>
                  </div>
                  <div>
                    <h3 className="text-lg font-semibold text-text-primary">{template.title}</h3>
                    <p className="text-text-secondary text-sm">{template.description}</p>
                  </div>
                </div>

                {/* Selection Indicator */}
                {selectedType === template.type && (
                  <div className="w-6 h-6 bg-purple-500 rounded-full flex items-center justify-center">
                    <Zap className="w-4 h-4 text-white" />
                  </div>
                )}
              </div>

              {/* Visual Diagram */}
              <div className="bg-navy-light/20 border border-gray-600/30 rounded-lg p-4 mb-4">
                <div className="text-xs text-text-tertiary mb-3 text-center">Workflow Diagram</div>
                {template.diagram}
              </div>

              {/* Use Case */}
              <div className="mb-4">
                <div className="text-sm font-medium text-green-400 mb-2">{template.useCase}</div>
              </div>

              {/* Pros and Cons */}
              <div className="grid grid-cols-2 gap-4 text-sm">
                <div>
                  <div className="font-medium text-green-400 mb-2">Advantages</div>
                  <ul className="space-y-1">
                    {template.pros.map((pro, index) => (
                      <li key={index} className="text-text-tertiary flex items-start">
                        <span className="text-green-400 mr-2">•</span>
                        <span>{pro}</span>
                      </li>
                    ))}
                  </ul>
                </div>
                <div>
                  <div className="font-medium text-yellow-400 mb-2">Considerations</div>
                  <ul className="space-y-1">
                    {template.cons.map((con, index) => (
                      <li key={index} className="text-text-tertiary flex items-start">
                        <span className="text-yellow-400 mr-2">•</span>
                        <span>{con}</span>
                      </li>
                    ))}
                  </ul>
                </div>
              </div>
            </div>
          ))}
        </div>

        {/* Output Mode Selection */}
        {selectedTemplate && (
          <div className="mt-8 border border-gray-600/30 rounded-lg p-6">
            <h4 className="text-lg font-semibold text-text-primary mb-4">Output Configuration</h4>
            <p className="text-text-secondary text-sm mb-4">
              Choose how you want to receive outputs from your team
            </p>

            <div className="space-y-3">
              {selectedTemplate.outputModes.map((mode) => (
                <label
                  key={mode.mode}
                  className={`
                    flex items-start space-x-3 p-4 border rounded-lg cursor-pointer transition-colors
                    ${selectedOutputMode === mode.mode
                      ? 'border-blue-electric bg-blue-electric/10'
                      : 'border-gray-600 hover:border-blue-electric/50'
                    }
                  `}
                >
                  <input
                    type="radio"
                    name="outputMode"
                    value={mode.mode}
                    checked={selectedOutputMode === mode.mode}
                    onChange={(e) => setSelectedOutputMode(e.target.value as any)}
                    className="mt-1"
                  />
                  <div>
                    <div className="font-medium text-text-primary">{mode.label}</div>
                    <div className="text-sm text-text-secondary">{mode.description}</div>
                  </div>
                </label>
              ))}
            </div>
          </div>
        )}

        {/* Custom Description (for custom workflow) */}
        {selectedType === 'custom' && (
          <div className="mt-6 border border-gray-600/30 rounded-lg p-6">
            <h4 className="text-lg font-semibold text-text-primary mb-4">Custom Workflow Description</h4>
            <textarea
              value={customDescription}
              onChange={(e) => setCustomDescription(e.target.value)}
              placeholder="Describe your custom workflow: how agents will interact, what data they'll share, and how the final output should be structured..."
              rows={4}
              className="w-full bg-navy-medium border border-gray-600 rounded p-3 text-text-primary placeholder-text-tertiary resize-none"
            />
          </div>
        )}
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
            ← Back to Team Basics
          </Button>

          <Button
            onClick={handleNext}
            disabled={!canProceed}
            size="lg"
            className="px-8 py-3 font-semibold"
          >
            Continue to Agent Assignment →
          </Button>
        </div>
      </div>
    </div>
  );
};