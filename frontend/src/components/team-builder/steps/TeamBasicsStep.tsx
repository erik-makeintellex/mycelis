/**
 * TeamBasicsStep - Step 1 of team building wizard
 *
 * Captures:
 * - Team name (required)
 * - Team description (optional but recommended)
 * - Team mission/purpose (required)
 * - Maximum team size (1-5 agents, default 5)
 *
 * Features:
 * - Real-time validation
 * - Character counters
 * - Helpful placeholder text
 * - Auto-save to Context7
 */

import React, { useEffect, useState } from 'react';
import { Users, Target, FileText, Hash } from 'lucide-react';
import { useTeamContext, useStepContext, useValidationContext } from '../../../contexts/TeamBuilderWorkflow';
import { Input } from '../../ui/Input';
import { Textarea } from '../../ui/Textarea';
import { Button } from '../../ui/Button';

export const TeamBasicsStep: React.FC = () => {
  const { teamBasics, updateTeamBasics } = useTeamContext();
  const { nextStep, markStepComplete } = useStepContext();
  const { validateCurrentStep, isStepValid } = useValidationContext();

  // Local state for real-time updates
  const [localData, setLocalData] = useState(teamBasics);
  const [hasUnsavedChanges, setHasUnsavedChanges] = useState(false);

  // Sync local state with context when teamBasics changes
  useEffect(() => {
    setLocalData(teamBasics);
    setHasUnsavedChanges(false);
  }, [teamBasics]);

  // Auto-save after user stops typing (debounced)
  useEffect(() => {
    const timeoutId = setTimeout(() => {
      if (hasUnsavedChanges) {
        updateTeamBasics(localData);
        setHasUnsavedChanges(false);
      }
    }, 500);

    return () => clearTimeout(timeoutId);
  }, [localData, hasUnsavedChanges, updateTeamBasics]);

  const handleInputChange = (field: keyof typeof localData, value: string | number) => {
    setLocalData(prev => ({ ...prev, [field]: value }));
    setHasUnsavedChanges(true);
  };

  const handleNext = () => {
    // Force save current data
    updateTeamBasics(localData);

    // Validate step
    const errors = validateCurrentStep();
    if (errors.length === 0) {
      markStepComplete('basics');
      nextStep();
    }
  };

  const canProceed = localData.name.trim().length > 0 && localData.mission.trim().length > 0;

  return (
    <div className="h-full flex flex-col">
      {/* Header */}
      <div className="bg-navy-medium border-b border-gray-700 px-12 py-8">
        <div className="flex items-center space-x-3 mb-4">
          <div className="p-2 bg-blue-electric/20 rounded-lg">
            <Users className="w-6 h-6 text-blue-electric" />
          </div>
          <div>
            <h2 className="text-2xl font-bold text-text-primary">Team Basics</h2>
            <p className="text-text-secondary">Define your team's identity and purpose</p>
          </div>
        </div>

        {/* Progress indicator for this step */}
        <div className="flex items-center space-x-2 text-sm text-text-tertiary">
          <span>Step 1 of 6</span>
          <span>•</span>
          <span className={canProceed ? 'text-green-400' : 'text-yellow-400'}>
            {canProceed ? 'Ready to continue' : 'Fill required fields'}
          </span>
        </div>
      </div>

      {/* Form Content */}
      <div className="flex-1 overflow-y-auto px-12 py-8 space-y-12 max-w-none">
        {/* Team Name */}
        <div className="space-y-4">
          <label className="block">
            <div className="flex items-center space-x-3 mb-4">
              <Target className="w-5 h-5 text-blue-electric" />
              <span className="text-lg font-semibold text-text-primary">Team Name</span>
              <span className="text-red-400 text-sm font-medium">*</span>
            </div>
            <div className="space-y-3">
              <Input
                type="text"
                value={localData.name}
                onChange={(e) => handleInputChange('name', e.target.value)}
                placeholder="e.g., Research Team Alpha, Data Analysis Squad"
                maxLength={100}
                className="text-lg p-4 h-14"
                style={{
                  backgroundColor: '#1E3A5F',
                  border: '2px solid #4B5563',
                  borderRadius: '8px'
                }}
              />
              <div className="flex justify-between items-center">
                <p className="text-xs text-text-tertiary">
                  Choose a clear, descriptive name
                </p>
                <span className="text-xs text-text-tertiary">
                  {localData.name.length}/100
                </span>
              </div>
            </div>
          </label>
        </div>

        {/* Team Description */}
        <div className="space-y-4">
          <label className="block">
            <div className="flex items-center space-x-3 mb-4">
              <FileText className="w-5 h-5 text-purple-400" />
              <span className="text-lg font-semibold text-text-primary">Team Description</span>
              <span className="text-text-tertiary text-sm bg-navy-light px-2 py-1 rounded">Optional</span>
            </div>
            <div className="space-y-3">
              <p className="text-sm text-text-secondary leading-relaxed">
                Brief overview of what this team does and when to use it.
              </p>
              <Textarea
                value={localData.description}
                onChange={(e) => handleInputChange('description', e.target.value)}
                placeholder="Example: Specializes in market research and competitive analysis for product teams."
                rows={2}
                maxLength={200}
                className="text-base p-4 resize-none"
                style={{
                  backgroundColor: '#1E3A5F',
                  border: '2px solid #4B5563',
                  borderRadius: '8px',
                  minHeight: '80px'
                }}
              />
              <div className="flex justify-between items-center">
                <p className="text-xs text-text-tertiary">
                  Keep it concise and helpful
                </p>
                <span className="text-xs text-text-tertiary">
                  {localData.description.length}/200
                </span>
              </div>
            </div>
          </label>
        </div>

        {/* Team Mission */}
        <div className="space-y-4">
          <label className="block">
            <div className="flex items-center space-x-3 mb-4">
              <Target className="w-5 h-5 text-green-400" />
              <span className="text-lg font-semibold text-text-primary">Team Mission & Purpose</span>
              <span className="text-red-400 text-sm font-medium">*</span>
            </div>
            <div className="space-y-3">
              <p className="text-sm text-text-secondary leading-relaxed">
                What should this team accomplish? Keep it clear and specific.
              </p>
              <Textarea
                value={localData.mission}
                onChange={(e) => handleInputChange('mission', e.target.value)}
                placeholder="Example: Research competitor pricing strategies and create executive reports with actionable insights within 48 hours."
                rows={3}
                maxLength={500}
                className="text-base p-4 resize-none leading-relaxed"
                style={{
                  backgroundColor: '#1E3A5F',
                  border: '2px solid #4B5563',
                  borderRadius: '8px',
                  minHeight: '100px'
                }}
              />
              <div className="flex justify-between items-center">
                <p className="text-xs text-text-tertiary">
                  Focus on key goals and deliverables
                </p>
                <span className="text-xs text-text-tertiary">
                  {localData.mission.length}/500
                </span>
              </div>
            </div>
          </label>
        </div>

        {/* Team Size */}
        <div className="space-y-4">
          <label className="block">
            <div className="flex items-center space-x-3 mb-4">
              <Hash className="w-5 h-5 text-orange-400" />
              <span className="text-lg font-semibold text-text-primary">Maximum Team Size</span>
            </div>
            <div className="space-y-4">
              <p className="text-sm text-text-secondary leading-relaxed">
                How many agents should this team have at most?
              </p>
              <div className="flex items-center space-x-6">
                <div className="flex items-center space-x-4">
                  {[1, 2, 3, 4, 5].map((size) => (
                    <button
                      key={size}
                      onClick={() => handleInputChange('maxSize', size)}
                      className={`
                        w-14 h-14 rounded-lg border-2 font-bold text-lg transition-all
                        ${localData.maxSize === size
                          ? 'bg-blue-electric text-navy-deep border-blue-electric shadow-lg'
                          : 'bg-navy-medium text-text-secondary border-gray-600 hover:border-blue-electric/50 hover:text-text-primary hover:scale-105'
                        }
                      `}
                    >
                      {size}
                    </button>
                  ))}
                </div>
                <div className="text-sm text-text-tertiary">
                  agents maximum
                </div>
              </div>
              <p className="text-xs text-text-tertiary leading-relaxed">
                💡 Smaller teams (1-2) are focused. Larger teams (4-5) handle complex tasks.
              </p>
            </div>
          </label>
        </div>

        {/* Configuration Preview */}
        <div className="bg-navy-light/20 border border-gray-600/30 rounded-lg p-5">
          <h3 className="font-semibold text-text-primary mb-4 flex items-center space-x-2">
            <Users className="w-4 h-4 text-blue-electric" />
            <span>Team Configuration Preview</span>
          </h3>

          <div className="grid grid-cols-1 gap-4 text-sm">
            <div className="flex justify-between items-center">
              <span className="text-text-tertiary">Team Name:</span>
              <span className="text-text-primary font-medium">
                {localData.name || 'Not specified'}
              </span>
            </div>

            <div className="flex justify-between items-center">
              <span className="text-text-tertiary">Maximum Size:</span>
              <span className="text-text-primary font-medium">
                {localData.maxSize} agent{localData.maxSize !== 1 ? 's' : ''}
              </span>
            </div>

            <div className="flex justify-between items-center">
              <span className="text-text-tertiary">Mission Defined:</span>
              <span className={`font-medium ${localData.mission.trim() ? 'text-green-400' : 'text-yellow-400'}`}>
                {localData.mission.trim() ? '✓ Yes' : '⚠ Required'}
              </span>
            </div>
          </div>
        </div>
      </div>

      {/* Footer Actions */}
      <div className="border-t border-gray-700 px-12 py-6">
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
            Continue to Workflow Type →
          </Button>
        </div>
      </div>
    </div>
  );
};