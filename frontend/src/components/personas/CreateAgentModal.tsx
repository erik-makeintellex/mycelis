/**
 * CreateAgentModal - Modal component for creating new agent personas
 * Implements the "Create with Intent" workflow for user-guided agent generation
 */

import React, { useState } from 'react';
import { Button } from '../ui/Button';
import { Input } from '../ui/Input';
import { Textarea } from '../ui/Textarea';
import { Select } from '../ui/Select';
import { X, Wand2 } from 'lucide-react';

interface CreateAgentModalProps {
  isOpen: boolean;
  onClose: () => void;
  onCreateAgent: (agentData: CreateAgentData) => void;
}

interface CreateAgentData {
  name: string;
  category: string;
  purpose: string;
}

const categories = [
  { value: 'research', label: 'Research & Analysis' },
  { value: 'content', label: 'Content & Documentation' },
  { value: 'orchestration', label: 'Team Orchestration' },
  { value: 'custom', label: 'Custom Agent' }
];

export const CreateAgentModal = ({ isOpen, onClose, onCreateAgent }: CreateAgentModalProps) => {
  const [formData, setFormData] = useState<CreateAgentData>({
    name: '',
    category: '',
    purpose: ''
  });

  const [isGenerating, setIsGenerating] = useState(false);

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();

    if (!formData.name.trim() || !formData.category || !formData.purpose.trim()) {
      return;
    }

    setIsGenerating(true);

    try {
      await onCreateAgent(formData);

      // Reset form
      setFormData({
        name: '',
        category: '',
        purpose: ''
      });

      onClose();
    } catch (error) {
      console.error('Error creating agent:', error);
    } finally {
      setIsGenerating(false);
    }
  };

  const handleClose = () => {
    if (!isGenerating) {
      setFormData({
        name: '',
        category: '',
        purpose: ''
      });
      onClose();
    }
  };

  if (!isOpen) return null;

  return (
    <div className="fixed inset-0 bg-black/50 flex items-center justify-center z-50 p-4">
      <div className="bg-navy-deep border border-gray-700 rounded-lg max-w-2xl w-full max-h-[90vh] overflow-y-auto">
        {/* Header */}
        <div className="flex items-center justify-between p-6 border-b border-gray-700">
          <div>
            <h2 className="text-xl font-semibold text-text-primary">
              Create a New Agent Persona
            </h2>
            <p className="text-sm text-text-secondary mt-1">
              Describe what you need and we'll generate a specialized agent for you
            </p>
          </div>
          <button
            onClick={handleClose}
            disabled={isGenerating}
            className="text-text-secondary hover:text-text-primary transition-colors p-1"
          >
            <X className="h-5 w-5" />
          </button>
        </div>

        {/* Form */}
        <form onSubmit={handleSubmit} className="p-6 space-y-6">
          {/* Agent Name */}
          <div>
            <label htmlFor="agent-name" className="block text-sm font-medium text-text-primary mb-2">
              Agent Name
            </label>
            <Input
              id="agent-name"
              type="text"
              placeholder="e.g., Marketing Research Specialist"
              value={formData.name}
              onChange={(e) => setFormData(prev => ({ ...prev, name: e.target.value }))}
              disabled={isGenerating}
              required
            />
          </div>

          {/* Category Selection */}
          <div>
            <label htmlFor="agent-category" className="block text-sm font-medium text-text-primary mb-2">
              Category <span className="text-red-400">*</span>
            </label>
            <Select
              id="agent-category"
              value={formData.category}
              onChange={(value) => setFormData(prev => ({ ...prev, category: value }))}
              disabled={isGenerating}
              placeholder="Choose the agent's primary function"
              required
            >
              {categories.map((category) => (
                <Select.Option key={category.value} value={category.value}>
                  {category.label}
                </Select.Option>
              ))}
            </Select>
            <p className="text-xs text-text-secondary mt-1">
              This helps determine what tools and capabilities the agent will have
            </p>
          </div>

          {/* Purpose Description */}
          <div>
            <label htmlFor="agent-purpose" className="block text-sm font-medium text-text-primary mb-2">
              Purpose & Intent <span className="text-red-400">*</span>
            </label>
            <Textarea
              id="agent-purpose"
              placeholder="Describe what you want this agent to do. Be specific about the tasks, outputs, and outcomes you're looking for.

Example: I need an agent that can research competitors' pricing strategies, analyze market positioning, and generate executive summaries with actionable insights for product pricing decisions."
              value={formData.purpose}
              onChange={(e) => setFormData(prev => ({ ...prev, purpose: e.target.value }))}
              disabled={isGenerating}
              rows={6}
              required
              className="resize-none"
            />
            <p className="text-xs text-text-secondary mt-1">
              The more specific you are, the better your agent will be at helping you achieve your goals
            </p>
          </div>

          {/* Actions */}
          <div className="flex justify-end gap-3 pt-4 border-t border-gray-700/30">
            <Button
              type="button"
              variant="ghost"
              size="md"
              onClick={handleClose}
              disabled={isGenerating}
            >
              Cancel
            </Button>
            <Button
              type="submit"
              size="md"
              disabled={isGenerating || !formData.name.trim() || !formData.category || !formData.purpose.trim()}
              className="min-w-[150px]"
            >
              {isGenerating ? (
                <>
                  <div className="animate-spin h-4 w-4 mr-2 border-2 border-current border-t-transparent rounded-full" />
                  Generating...
                </>
              ) : (
                <>
                  <Wand2 className="h-4 w-4 mr-2 group-hover:animate-pulse" />
                  Generate Agent
                </>
              )}
            </Button>
          </div>
        </form>
      </div>
    </div>
  );
};