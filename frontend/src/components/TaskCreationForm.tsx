/**
 * Task Creation Form Component
 * Form for creating executive brief tasks
 */

import React, { useState } from 'react';
import { Loader2, FileText } from 'lucide-react';

interface TaskCreationFormProps {
  onSubmit: (data: any) => Promise<void>;
  isLoading: boolean;
}

export const TaskCreationForm: React.FC<TaskCreationFormProps> = ({
  onSubmit,
  isLoading
}) => {
  const [formData, setFormData] = useState({
    title: '',
    description: '',
    priority: 'medium' as 'low' | 'medium' | 'high' | 'urgent',
    company_name: '',
    analysis_period: 'Q4 2024',
    include_competitors: true,
    include_financial: true,
    include_market_trends: true,
    output_format: 'executive_summary',
    deadline: ''
  });

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    if (isLoading) return;

    const deadline = formData.deadline ? new Date(formData.deadline).getTime() / 1000 : undefined;

    await onSubmit({
      title: formData.title,
      description: formData.description,
      priority: formData.priority,
      parameters: {
        company_name: formData.company_name,
        analysis_period: formData.analysis_period,
        include_competitors: formData.include_competitors,
        include_financial: formData.include_financial,
        include_market_trends: formData.include_market_trends,
        output_format: formData.output_format,
      },
      deadline,
      metadata: {
        requester: 'Executive',
        department: 'executive',
        urgency: formData.priority,
      }
    });

    // Reset form after successful submission
    setFormData({
      title: '',
      description: '',
      priority: 'medium',
      company_name: '',
      analysis_period: 'Q4 2024',
      include_competitors: true,
      include_financial: true,
      include_market_trends: true,
      output_format: 'executive_summary',
      deadline: ''
    });
  };

  const handleChange = (field: string, value: any) => {
    setFormData(prev => ({ ...prev, [field]: value }));
  };

  return (
    <form onSubmit={handleSubmit} className="space-y-6">
      <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
        {/* Task Title */}
        <div className="space-y-2">
          <label htmlFor="title" className="block text-sm font-medium text-primary">
            Brief Title *
          </label>
          <input
            type="text"
            id="title"
            value={formData.title}
            onChange={(e) => handleChange('title', e.target.value)}
            className="w-full px-3 py-2 bg-navy-deep border border-blue-electric/30 rounded-lg text-primary placeholder-text-secondary focus:outline-none focus:border-blue-electric focus:ring-1 focus:ring-blue-electric"
            placeholder="e.g., Q4 2024 Executive Performance Brief"
            required
          />
        </div>

        {/* Priority */}
        <div className="space-y-2">
          <label htmlFor="priority" className="block text-sm font-medium text-primary">
            Priority *
          </label>
          <select
            id="priority"
            value={formData.priority}
            onChange={(e) => handleChange('priority', e.target.value)}
            className="w-full px-3 py-2 bg-navy-deep border border-blue-electric/30 rounded-lg text-primary focus:outline-none focus:border-blue-electric focus:ring-1 focus:ring-blue-electric"
            required
          >
            <option value="low">Low</option>
            <option value="medium">Medium</option>
            <option value="high">High</option>
            <option value="urgent">Urgent</option>
          </select>
        </div>
      </div>

      {/* Description */}
      <div className="space-y-2">
        <label htmlFor="description" className="block text-sm font-medium text-primary">
          Description *
        </label>
        <textarea
          id="description"
          value={formData.description}
          onChange={(e) => handleChange('description', e.target.value)}
          rows={3}
          className="w-full px-3 py-2 bg-navy-deep border border-blue-electric/30 rounded-lg text-primary placeholder-text-secondary focus:outline-none focus:border-blue-electric focus:ring-1 focus:ring-blue-electric"
          placeholder="Describe what should be included in this executive brief..."
          required
        />
      </div>

      <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
        {/* Company Name */}
        <div className="space-y-2">
          <label htmlFor="company_name" className="block text-sm font-medium text-primary">
            Company Name *
          </label>
          <input
            type="text"
            id="company_name"
            value={formData.company_name}
            onChange={(e) => handleChange('company_name', e.target.value)}
            className="w-full px-3 py-2 bg-navy-deep border border-blue-electric/30 rounded-lg text-primary placeholder-text-secondary focus:outline-none focus:border-blue-electric focus:ring-1 focus:ring-blue-electric"
            placeholder="e.g., MYCELIS Corp"
            required
          />
        </div>

        {/* Analysis Period */}
        <div className="space-y-2">
          <label htmlFor="analysis_period" className="block text-sm font-medium text-primary">
            Analysis Period
          </label>
          <select
            id="analysis_period"
            value={formData.analysis_period}
            onChange={(e) => handleChange('analysis_period', e.target.value)}
            className="w-full px-3 py-2 bg-navy-deep border border-blue-electric/30 rounded-lg text-primary focus:outline-none focus:border-blue-electric focus:ring-1 focus:ring-blue-electric"
          >
            <option value="Q1 2024">Q1 2024</option>
            <option value="Q2 2024">Q2 2024</option>
            <option value="Q3 2024">Q3 2024</option>
            <option value="Q4 2024">Q4 2024</option>
            <option value="FY 2024">FY 2024</option>
            <option value="YTD 2024">YTD 2024</option>
          </select>
        </div>
      </div>

      {/* Analysis Options */}
      <div className="space-y-4">
        <h4 className="text-sm font-medium text-primary">Analysis Options</h4>
        <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
          <label className="flex items-center space-x-2 cursor-pointer">
            <input
              type="checkbox"
              checked={formData.include_competitors}
              onChange={(e) => handleChange('include_competitors', e.target.checked)}
              className="rounded border-gray-300 text-blue-electric focus:ring-blue-electric"
            />
            <span className="text-sm text-secondary">Include Competitor Analysis</span>
          </label>
          
          <label className="flex items-center space-x-2 cursor-pointer">
            <input
              type="checkbox"
              checked={formData.include_financial}
              onChange={(e) => handleChange('include_financial', e.target.checked)}
              className="rounded border-gray-300 text-blue-electric focus:ring-blue-electric"
            />
            <span className="text-sm text-secondary">Include Financial Metrics</span>
          </label>
          
          <label className="flex items-center space-x-2 cursor-pointer">
            <input
              type="checkbox"
              checked={formData.include_market_trends}
              onChange={(e) => handleChange('include_market_trends', e.target.checked)}
              className="rounded border-gray-300 text-blue-electric focus:ring-blue-electric"
            />
            <span className="text-sm text-secondary">Include Market Trends</span>
          </label>
        </div>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
        {/* Output Format */}
        <div className="space-y-2">
          <label htmlFor="output_format" className="block text-sm font-medium text-primary">
            Output Format
          </label>
          <select
            id="output_format"
            value={formData.output_format}
            onChange={(e) => handleChange('output_format', e.target.value)}
            className="w-full px-3 py-2 bg-navy-deep border border-blue-electric/30 rounded-lg text-primary focus:outline-none focus:border-blue-electric focus:ring-1 focus:ring-blue-electric"
          >
            <option value="executive_summary">Executive Summary</option>
            <option value="detailed_report">Detailed Report</option>
            <option value="presentation_slides">Presentation Slides</option>
            <option value="dashboard_metrics">Dashboard Metrics</option>
          </select>
        </div>

        {/* Deadline */}
        <div className="space-y-2">
          <label htmlFor="deadline" className="block text-sm font-medium text-primary">
            Deadline (Optional)
          </label>
          <input
            type="datetime-local"
            id="deadline"
            value={formData.deadline}
            onChange={(e) => handleChange('deadline', e.target.value)}
            className="w-full px-3 py-2 bg-navy-deep border border-blue-electric/30 rounded-lg text-primary focus:outline-none focus:border-blue-electric focus:ring-1 focus:ring-blue-electric"
          />
        </div>
      </div>

      {/* Task Preview */}
      <div className="bg-navy-deep/50 rounded-lg p-4 space-y-2">
        <h4 className="text-sm font-medium text-primary">Task Preview</h4>
        <div className="text-sm text-secondary space-y-1">
          <div><strong>Title:</strong> {formData.title || 'Enter title...'}</div>
          <div><strong>Company:</strong> {formData.company_name || 'Enter company...'}</div>
          <div><strong>Period:</strong> {formData.analysis_period}</div>
          <div><strong>Priority:</strong> {formData.priority}</div>
          <div><strong>Format:</strong> {formData.output_format.replace('_', ' ').replace(/\b\w/g, l => l.toUpperCase())}</div>
        </div>
      </div>

      {/* Submit Button */}
      <button
        type="submit"
        disabled={isLoading || !formData.title || !formData.description || !formData.company_name}
        className="w-full btn btn-primary disabled:opacity-50 disabled:cursor-not-allowed"
      >
        {isLoading ? (
          <>
            <Loader2 size={16} className="animate-spin" />
            Creating Task...
          </>
        ) : (
          <>
            <FileText size={16} />
            Create Executive Brief Task
          </>
        )}
      </button>

      {/* Estimation Note */}
      <div className="bg-blue-electric/10 border border-blue-electric/20 rounded-lg p-4">
        <p className="text-sm text-blue-electric">
          <strong>Estimated completion time:</strong> 3-5 minutes for executive summary format. 
          Complex analyses may take longer depending on data availability and requirements.
        </p>
      </div>
    </form>
  );
};