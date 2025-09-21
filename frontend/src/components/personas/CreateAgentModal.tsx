/**
 * CreateAgentModal - Modal component for creating new agent personas
 * Implements the "Create with Intent" workflow for user-guided agent generation
 */

import React, { useState } from 'react';
import { Button } from '../ui/Button';
import { Input } from '../ui/Input';
import { Textarea } from '../ui/Textarea';
import { Select } from '../ui/Select';
import { Wand2 } from 'lucide-react';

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
    <div className="w-full h-full flex flex-col bg-navy-deep border-l border-gray-700 overflow-y-auto">
        {/* Header */}
        <div className="border-b border-gray-700" style={{ padding: '40px 40px 32px 40px' }}>
          <div style={{ marginLeft: '16px', marginTop: '16px' }}>
            <h2 className="text-3xl font-bold text-text-primary">
              Create a New Agent Persona
            </h2>
            <p className="text-lg text-text-secondary mt-2">
              Describe what you need and we'll generate a specialized agent for you
            </p>
          </div>
        </div>

        {/* Form */}
        <form onSubmit={handleSubmit} style={{ padding: '40px', display: 'flex', flexDirection: 'column', gap: '32px', flex: 1 }}>
          {/* Agent Name */}
          <div style={{ marginLeft: '16px', marginRight: '16px' }}>
            <label
              htmlFor="agent-name"
              className="block text-text-primary"
              style={{
                fontSize: '18px',
                fontWeight: '700',
                marginBottom: '12px',
                color: '#FFFFFF'
              }}
            >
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
              style={{
                fontSize: '16px',
                padding: '16px',
                height: '48px',
                border: '2px solid #4B5563',
                backgroundColor: '#1E3A5F',
                borderRadius: '8px',
                fontWeight: '500',
                width: '90%',
                maxWidth: '500px'
              }}
            />
          </div>

          {/* Category Selection */}
          <div style={{ marginLeft: '16px', marginRight: '16px' }}>
            <label
              htmlFor="agent-category"
              className="block text-text-primary"
              style={{
                fontSize: '18px',
                fontWeight: '700',
                marginBottom: '12px',
                color: '#FFFFFF'
              }}
            >
              Category <span style={{ color: '#F87171', fontSize: '16px' }}>*</span>
            </label>
            <Select
              id="agent-category"
              value={formData.category}
              onChange={(value) => setFormData(prev => ({ ...prev, category: value }))}
              disabled={isGenerating}
              placeholder="Choose the agent's primary function"
              required
              style={{
                fontSize: '16px',
                padding: '12px 16px',
                height: '52px',
                border: '2px solid #4B5563',
                backgroundColor: '#1E3A5F',
                borderRadius: '8px',
                fontWeight: '500',
                width: '90%',
                maxWidth: '500px',
                lineHeight: '1.4'
              }}
            >
              {categories.map((category) => (
                <Select.Option key={category.value} value={category.value}>
                  {category.label}
                </Select.Option>
              ))}
            </Select>
            <p style={{ fontSize: '14px', color: '#9CA3AF', marginTop: '8px', lineHeight: '1.5' }}>
              This helps determine what tools and capabilities the agent will have
            </p>
          </div>

          {/* Purpose Description */}
          <div style={{ flex: 1, marginLeft: '16px', marginRight: '16px' }}>
            <label
              htmlFor="agent-purpose"
              className="block text-text-primary"
              style={{
                fontSize: '18px',
                fontWeight: '700',
                marginBottom: '12px',
                color: '#FFFFFF'
              }}
            >
              Purpose & Intent <span style={{ color: '#F87171', fontSize: '16px' }}>*</span>
            </label>
            <Textarea
              id="agent-purpose"
              placeholder="Describe what you want this agent to do. Be specific about the tasks, outputs, and outcomes you're looking for.

Example: I need an agent that can research competitors' pricing strategies, analyze market positioning, and generate executive summaries with actionable insights for product pricing decisions."
              value={formData.purpose}
              onChange={(e) => setFormData(prev => ({ ...prev, purpose: e.target.value }))}
              disabled={isGenerating}
              rows={12}
              required
              style={{
                fontSize: '16px',
                padding: '16px',
                border: '2px solid #4B5563',
                backgroundColor: '#1E3A5F',
                borderRadius: '8px',
                minHeight: '240px',
                lineHeight: '1.5',
                resize: 'none',
                fontWeight: '500',
                width: '95%',
                maxWidth: '650px'
              }}
            />
            <p style={{ fontSize: '14px', color: '#9CA3AF', marginTop: '8px', lineHeight: '1.5' }}>
              The more specific you are, the better your agent will be at helping you achieve your goals
            </p>
          </div>

          {/* Actions */}
          <div className="flex justify-end gap-6 pt-8 border-t border-gray-700/30 mt-auto">
            <Button
              type="button"
              variant="ghost"
              size="lg"
              onClick={handleClose}
              disabled={isGenerating}
              className="text-lg px-8 py-4 h-14 font-semibold"
            >
              Cancel
            </Button>
            <Button
              type="submit"
              size="lg"
              disabled={isGenerating || !formData.name.trim() || !formData.category || !formData.purpose.trim()}
              className="min-w-[200px] text-lg px-8 py-4 h-14 font-bold text-navy-deep bg-blue-electric hover:bg-blue-electric/90"
            >
              {isGenerating ? (
                <>
                  <div className="animate-spin h-5 w-5 mr-3 border-2 border-current border-t-transparent rounded-full" />
                  Generating...
                </>
              ) : (
                <>
                  <Wand2 className="h-5 w-5 mr-3 group-hover:animate-pulse" />
                  Generate Agent
                </>
              )}
            </Button>
          </div>
        </form>
    </div>
  );
};