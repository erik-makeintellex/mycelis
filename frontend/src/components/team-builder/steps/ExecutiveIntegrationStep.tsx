/**
 * ExecutiveIntegrationStep - Step 5 of team building wizard
 *
 * Configures executive briefing and reporting capabilities:
 * - Report format and structure preferences
 * - Delivery scheduling and automation
 * - Executive summary templates
 * - Integration with existing reporting workflows
 * - Stakeholder notification settings
 */

import React, { useEffect, useState } from 'react';
import { FileText, Clock, Users, Settings, Mail, Calendar, CheckCircle, AlertCircle, Download, Eye } from 'lucide-react';
import { useExecutiveContext, useStepContext, useTeamContext, useValidationContext } from '../../../contexts/TeamBuilderWorkflow';
import { Input } from '../../ui/Input';
import { Textarea } from '../../ui/Textarea';
import { Button } from '../../ui/Button';

interface ReportTemplate {
  id: string;
  name: string;
  description: string;
  format: 'executive_summary' | 'detailed_analysis' | 'action_items' | 'data_visualization';
  estimatedLength: string;
  sections: string[];
}

interface DeliveryOption {
  id: string;
  name: string;
  description: string;
  frequency: 'immediate' | 'daily' | 'weekly' | 'monthly' | 'on_demand';
  icon: React.ReactNode;
}

const REPORT_TEMPLATES: ReportTemplate[] = [
  {
    id: 'executive_summary',
    name: 'Executive Summary',
    description: 'Concise high-level overview with key findings and recommendations',
    format: 'executive_summary',
    estimatedLength: '1-2 pages',
    sections: ['Executive Summary', 'Key Findings', 'Recommendations', 'Next Steps']
  },
  {
    id: 'detailed_analysis',
    name: 'Detailed Analysis Report',
    description: 'Comprehensive analysis with supporting data and methodology',
    format: 'detailed_analysis',
    estimatedLength: '5-10 pages',
    sections: ['Executive Summary', 'Methodology', 'Detailed Findings', 'Data Analysis', 'Conclusions', 'Appendices']
  },
  {
    id: 'action_items',
    name: 'Action Items & Tasks',
    description: 'Structured list of actionable items with priorities and timelines',
    format: 'action_items',
    estimatedLength: '2-3 pages',
    sections: ['Priority Actions', 'Timeline', 'Resource Requirements', 'Success Metrics']
  },
  {
    id: 'data_visualization',
    name: 'Data & Visualization Report',
    description: 'Data-heavy report with charts, graphs, and visual insights',
    format: 'data_visualization',
    estimatedLength: '3-5 pages',
    sections: ['Key Metrics', 'Trend Analysis', 'Visual Insights', 'Data Summary']
  }
];

const DELIVERY_OPTIONS: DeliveryOption[] = [
  {
    id: 'immediate',
    name: 'Immediate Delivery',
    description: 'Send reports as soon as team completes work',
    frequency: 'immediate',
    icon: <Clock className="w-4 h-4" />
  },
  {
    id: 'daily',
    name: 'Daily Summary',
    description: 'Consolidated daily briefing at end of business day',
    frequency: 'daily',
    icon: <Calendar className="w-4 h-4" />
  },
  {
    id: 'weekly',
    name: 'Weekly Digest',
    description: 'Comprehensive weekly summary every Friday',
    frequency: 'weekly',
    icon: <Calendar className="w-4 h-4" />
  },
  {
    id: 'on_demand',
    name: 'On-Demand Only',
    description: 'Generate reports only when manually requested',
    frequency: 'on_demand',
    icon: <Download className="w-4 h-4" />
  }
];

export const ExecutiveIntegrationStep: React.FC = () => {
  const { executiveConfig, updateExecutiveConfig } = useExecutiveContext();
  const { nextStep, markStepComplete } = useStepContext();
  const { teamBasics } = useTeamContext();
  const { validateCurrentStep } = useValidationContext();

  // Local state for form management
  const [localConfig, setLocalConfig] = useState(executiveConfig);
  const [hasUnsavedChanges, setHasUnsavedChanges] = useState(false);
  const [previewMode, setPreviewMode] = useState(false);

  // Sync local state with context
  useEffect(() => {
    setLocalConfig(executiveConfig);
    setHasUnsavedChanges(false);
  }, [executiveConfig]);

  // Auto-save debounced updates
  useEffect(() => {
    const timeoutId = setTimeout(() => {
      if (hasUnsavedChanges) {
        updateExecutiveConfig(localConfig);
        setHasUnsavedChanges(false);
      }
    }, 500);

    return () => clearTimeout(timeoutId);
  }, [localConfig, hasUnsavedChanges, updateExecutiveConfig]);

  const handleConfigChange = (field: string, value: any) => {
    setLocalConfig(prev => ({ ...prev, [field]: value }));
    setHasUnsavedChanges(true);
  };

  const handleTemplateSelect = (template: ReportTemplate) => {
    handleConfigChange('selectedTemplate', template);
    handleConfigChange('reportFormat', template.format);
    handleConfigChange('reportSections', template.sections);
  };

  const handleDeliverySelect = (delivery: DeliveryOption) => {
    handleConfigChange('deliveryOptions', {
      ...localConfig.deliveryOptions,
      frequency: delivery.frequency,
      method: delivery.id
    });
  };

  const handleStakeholderAdd = () => {
    const newStakeholder = {
      id: `stakeholder_${Date.now()}`,
      name: '',
      email: '',
      role: '',
      notificationPreferences: ['email']
    };

    handleConfigChange('stakeholders', [
      ...localConfig.stakeholders,
      newStakeholder
    ]);
  };

  const handleStakeholderUpdate = (index: number, field: string, value: string) => {
    const updatedStakeholders = [...localConfig.stakeholders];
    updatedStakeholders[index] = {
      ...updatedStakeholders[index],
      [field]: value
    };
    handleConfigChange('stakeholders', updatedStakeholders);
  };

  const handleStakeholderRemove = (index: number) => {
    const updatedStakeholders = localConfig.stakeholders.filter((_, i) => i !== index);
    handleConfigChange('stakeholders', updatedStakeholders);
  };

  const handleNext = () => {
    // Force save current data
    updateExecutiveConfig(localConfig);

    // Validate step
    const errors = validateCurrentStep();
    if (errors.length === 0) {
      markStepComplete('executive');
      nextStep();
    }
  };

  const canProceed = localConfig.selectedTemplate && localConfig.deliveryOptions.frequency && localConfig.stakeholders.length > 0;

  return (
    <div className="h-full flex flex-col">
      {/* Header */}
      <div className="bg-navy-medium border-b border-gray-700 p-6">
        <div className="flex items-center space-x-3 mb-4">
          <div className="p-2 bg-purple-500/20 rounded-lg">
            <FileText className="w-6 h-6 text-purple-400" />
          </div>
          <div>
            <h2 className="text-2xl font-bold text-text-primary">Executive Brief Integration</h2>
            <p className="text-text-secondary">Configure reporting and stakeholder communication</p>
          </div>
        </div>

        {/* Progress indicator */}
        <div className="flex items-center space-x-2 text-sm text-text-tertiary">
          <span>Step 5 of 6</span>
          <span>•</span>
          <span className={canProceed ? 'text-green-400' : 'text-yellow-400'}>
            {canProceed ? 'Configuration complete' : 'Select template and delivery options'}
          </span>
        </div>
      </div>

      {/* Form Content */}
      <div className="flex-1 overflow-y-auto p-6 space-y-8">

        {/* Report Template Selection */}
        <div className="space-y-4">
          <div className="flex items-center justify-between">
            <h3 className="text-lg font-semibold text-text-primary flex items-center space-x-2">
              <FileText className="w-5 h-5 text-purple-400" />
              <span>Report Template</span>
            </h3>
            {previewMode && (
              <Button
                onClick={() => setPreviewMode(false)}
                variant="outline"
                size="sm"
                className="flex items-center space-x-2"
              >
                <Settings className="w-4 h-4" />
                <span>Configure</span>
              </Button>
            )}
          </div>

          <p className="text-text-secondary text-sm">
            Choose how your team's findings will be formatted and presented to stakeholders
          </p>

          <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
            {REPORT_TEMPLATES.map((template) => (
              <button
                key={template.id}
                onClick={() => handleTemplateSelect(template)}
                className={`
                  text-left p-4 rounded-lg border-2 transition-all
                  ${localConfig.selectedTemplate?.id === template.id
                    ? 'bg-purple-500/10 border-purple-500/50 ring-2 ring-purple-500/20'
                    : 'bg-navy-medium/50 border-gray-600/30 hover:border-purple-500/30 hover:bg-purple-500/5'
                  }
                `}
              >
                <div className="flex items-start justify-between mb-2">
                  <h4 className="font-medium text-text-primary">{template.name}</h4>
                  <span className="text-xs text-text-tertiary bg-gray-700 px-2 py-1 rounded">
                    {template.estimatedLength}
                  </span>
                </div>
                <p className="text-sm text-text-secondary mb-3">{template.description}</p>
                <div className="flex flex-wrap gap-1">
                  {template.sections.slice(0, 3).map((section, index) => (
                    <span key={index} className="text-xs bg-gray-600/50 text-text-tertiary px-2 py-0.5 rounded">
                      {section}
                    </span>
                  ))}
                  {template.sections.length > 3 && (
                    <span className="text-xs text-text-tertiary">
                      +{template.sections.length - 3} more
                    </span>
                  )}
                </div>
              </button>
            ))}
          </div>
        </div>

        {/* Custom Instructions */}
        {localConfig.selectedTemplate && (
          <div className="space-y-3">
            <label className="block">
              <div className="flex items-center space-x-2 mb-3">
                <Settings className="w-4 h-4 text-blue-electric" />
                <span className="font-semibold text-text-primary">Custom Instructions</span>
                <span className="text-text-tertiary text-sm">(Optional)</span>
              </div>
              <Textarea
                value={localConfig.customInstructions || ''}
                onChange={(e) => handleConfigChange('customInstructions', e.target.value)}
                placeholder="Any specific formatting, tone, or content requirements for your reports. For example: 'Focus on ROI metrics', 'Use bullet points for action items', 'Include competitive analysis section'..."
                rows={3}
                maxLength={500}
                className="text-base p-4 resize-none"
                style={{
                  backgroundColor: '#1E3A5F',
                  border: '2px solid #4B5563',
                  borderRadius: '8px'
                }}
              />
              <div className="flex justify-between items-center mt-2">
                <p className="text-sm text-text-tertiary">
                  Customize the report content and style for your specific needs
                </p>
                <span className="text-xs text-text-tertiary">
                  {(localConfig.customInstructions || '').length}/500
                </span>
              </div>
            </label>
          </div>
        )}

        {/* Delivery Options */}
        <div className="space-y-4">
          <h3 className="text-lg font-semibold text-text-primary flex items-center space-x-2">
            <Clock className="w-5 h-5 text-green-400" />
            <span>Delivery Schedule</span>
          </h3>

          <p className="text-text-secondary text-sm">
            Configure when and how reports are delivered to stakeholders
          </p>

          <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
            {DELIVERY_OPTIONS.map((option) => (
              <button
                key={option.id}
                onClick={() => handleDeliverySelect(option)}
                className={`
                  text-left p-4 rounded-lg border-2 transition-all flex items-start space-x-3
                  ${localConfig.deliveryOptions.method === option.id
                    ? 'bg-green-500/10 border-green-500/50 ring-2 ring-green-500/20'
                    : 'bg-navy-medium/50 border-gray-600/30 hover:border-green-500/30 hover:bg-green-500/5'
                  }
                `}
              >
                <div className="flex-shrink-0 mt-0.5 text-green-400">
                  {option.icon}
                </div>
                <div>
                  <h4 className="font-medium text-text-primary mb-1">{option.name}</h4>
                  <p className="text-sm text-text-secondary">{option.description}</p>
                </div>
              </button>
            ))}
          </div>
        </div>

        {/* Stakeholder Management */}
        <div className="space-y-4">
          <div className="flex items-center justify-between">
            <h3 className="text-lg font-semibold text-text-primary flex items-center space-x-2">
              <Users className="w-5 h-5 text-orange-400" />
              <span>Stakeholders</span>
            </h3>
            <Button
              onClick={handleStakeholderAdd}
              variant="outline"
              size="sm"
              className="flex items-center space-x-2"
            >
              <Users className="w-4 h-4" />
              <span>Add Stakeholder</span>
            </Button>
          </div>

          <p className="text-text-secondary text-sm">
            Define who should receive reports and their notification preferences
          </p>

          <div className="space-y-3">
            {localConfig.stakeholders.map((stakeholder, index) => (
              <div key={stakeholder.id} className="bg-navy-light/20 border border-gray-600/30 rounded-lg p-4">
                <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
                  <div>
                    <label className="block text-sm font-medium text-text-secondary mb-2">
                      Name
                    </label>
                    <Input
                      type="text"
                      value={stakeholder.name}
                      onChange={(e) => handleStakeholderUpdate(index, 'name', e.target.value)}
                      placeholder="Full name"
                      className="text-sm"
                    />
                  </div>
                  <div>
                    <label className="block text-sm font-medium text-text-secondary mb-2">
                      Email
                    </label>
                    <Input
                      type="email"
                      value={stakeholder.email}
                      onChange={(e) => handleStakeholderUpdate(index, 'email', e.target.value)}
                      placeholder="email@company.com"
                      className="text-sm"
                    />
                  </div>
                  <div>
                    <label className="block text-sm font-medium text-text-secondary mb-2">
                      Role/Title
                    </label>
                    <div className="flex space-x-2">
                      <Input
                        type="text"
                        value={stakeholder.role}
                        onChange={(e) => handleStakeholderUpdate(index, 'role', e.target.value)}
                        placeholder="CEO, Manager, etc."
                        className="text-sm flex-1"
                      />
                      <button
                        onClick={() => handleStakeholderRemove(index)}
                        className="flex-shrink-0 p-2 text-red-400 hover:bg-red-500/10 rounded"
                      >
                        <AlertCircle className="w-4 h-4" />
                      </button>
                    </div>
                  </div>
                </div>
              </div>
            ))}

            {localConfig.stakeholders.length === 0 && (
              <div className="text-center py-8 border-2 border-dashed border-gray-600/30 rounded-lg">
                <Users className="w-8 h-8 text-gray-500 mx-auto mb-2" />
                <p className="text-text-secondary">No stakeholders added yet</p>
                <p className="text-text-tertiary text-sm">Add stakeholders to receive executive reports</p>
              </div>
            )}
          </div>
        </div>

        {/* Configuration Preview */}
        {localConfig.selectedTemplate && localConfig.deliveryOptions.frequency && (
          <div className="bg-blue-electric/10 border border-blue-electric/30 rounded-lg p-5">
            <h3 className="font-semibold text-text-primary mb-4 flex items-center space-x-2">
              <Eye className="w-4 h-4 text-blue-electric" />
              <span>Executive Brief Configuration Summary</span>
            </h3>

            <div className="space-y-3 text-sm">
              <div className="flex justify-between">
                <span className="text-text-tertiary">Report Template:</span>
                <span className="text-text-primary font-medium">
                  {localConfig.selectedTemplate.name}
                </span>
              </div>

              <div className="flex justify-between">
                <span className="text-text-tertiary">Delivery Schedule:</span>
                <span className="text-text-primary font-medium capitalize">
                  {localConfig.deliveryOptions.frequency?.replace('_', ' ')}
                </span>
              </div>

              <div className="flex justify-between">
                <span className="text-text-tertiary">Stakeholders:</span>
                <span className="text-text-primary font-medium">
                  {localConfig.stakeholders.length} configured
                </span>
              </div>

              <div className="flex justify-between">
                <span className="text-text-tertiary">Team Mission:</span>
                <span className="text-text-primary font-medium">
                  {teamBasics.name || 'Team configured'}
                </span>
              </div>

              {localConfig.customInstructions && (
                <div>
                  <span className="text-text-tertiary font-medium block mb-1">Custom Instructions:</span>
                  <p className="text-text-tertiary text-xs leading-relaxed">
                    {localConfig.customInstructions}
                  </p>
                </div>
              )}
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

          <div className="flex space-x-3">
            <Button
              onClick={() => setPreviewMode(!previewMode)}
              variant="outline"
              disabled={!localConfig.selectedTemplate}
              className="px-6 py-3"
            >
              <Eye className="w-4 h-4 mr-2" />
              Preview Report
            </Button>

            <Button
              onClick={handleNext}
              disabled={!canProceed}
              size="lg"
              className="px-8 py-3 font-semibold"
            >
              Continue to Deploy & Test →
            </Button>
          </div>
        </div>
      </div>
    </div>
  );
};