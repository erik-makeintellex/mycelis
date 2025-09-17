/**
 * Detailed view modal component for displaying complete agent persona information.
 *
 * Provides comprehensive view of selected persona including full system prompt,
 * tool configuration, and metadata in an overlay modal. Supports editing and
 * management actions for individual personas with proper modal behavior and
 * escape handling.
 *
 * @param persona - Selected agent persona to display in detail
 * @param onClose - Callback to close the modal view
 * @returns {JSX.Element} Modal overlay with complete persona details
 */

import React from 'react';
import { type AgentPersona } from '../../services/agentPersonas';

interface PersonaDetailsProps {
  persona: AgentPersona;
  onClose: () => void;
}

export const PersonaDetails: React.FC<PersonaDetailsProps> = ({ persona, onClose }) => {
  const getToolIcon = (toolName: string): string => {
    switch (toolName) {
      case 'web_search':
        return '🔍';
      case 'write_text_file':
        return '📝';
      default:
        return '🔧';
    }
  };

  // Handle escape key to close modal
  React.useEffect(() => {
    const handleEscape = (e: KeyboardEvent) => {
      if (e.key === 'Escape') {
        onClose();
      }
    };

    document.addEventListener('keydown', handleEscape);
    return () => document.removeEventListener('keydown', handleEscape);
  }, [onClose]);

  // Handle backdrop click to close modal
  const handleBackdropClick = (e: React.MouseEvent<HTMLDivElement>) => {
    if (e.target === e.currentTarget) {
      onClose();
    }
  };

  return (
    <div
      className="fixed inset-0 bg-black/50 flex items-center justify-center p-6 z-50"
      onClick={handleBackdropClick}
    >
      <div className="card max-w-2xl w-full max-h-[80vh] overflow-y-auto">
        <div className="flex items-center justify-between mb-6">
          <h2 className="text-xl font-bold text-primary">Agent Details</h2>
          <button
            onClick={onClose}
            className="btn btn-ghost"
            aria-label="Close details"
          >
            ✕
          </button>
        </div>

        <div className="space-y-4">
          <div>
            <label className="text-sm font-medium text-primary">Name</label>
            <p className="text-secondary">{persona.name}</p>
          </div>

          <div>
            <label className="text-sm font-medium text-primary">Description</label>
            <p className="text-secondary">{persona.description || "No description"}</p>
          </div>

          <div>
            <label className="text-sm font-medium text-primary">Status</label>
            <p className={`text-sm ${persona.is_active ? 'text-green-400' : 'text-secondary'}`}>
              {persona.is_active ? 'Active' : 'Inactive'}
            </p>
          </div>

          <div>
            <label className="text-sm font-medium text-primary">Provider & Model</label>
            <p className="text-secondary">
              {persona.default_provider || 'Not specified'} - {persona.default_model || 'Not specified'}
            </p>
          </div>

          <div>
            <label className="text-sm font-medium text-primary">Tools</label>
            <div className="flex flex-wrap gap-2 mt-2">
              {persona.allowed_tools.map((tool) => (
                <span
                  key={tool}
                  className="inline-flex items-center gap-1 px-3 py-1 bg-navy-medium/50 rounded-full text-sm text-secondary"
                >
                  <span>{getToolIcon(tool)}</span>
                  {tool}
                </span>
              ))}
            </div>
          </div>

          <div>
            <label className="text-sm font-medium text-primary">System Prompt</label>
            <pre className="bg-navy-deep/50 p-4 rounded text-xs text-secondary font-mono overflow-x-auto whitespace-pre-wrap mt-2">
              {persona.system_prompt}
            </pre>
          </div>

          <div className="grid grid-cols-2 gap-4">
            <div>
              <label className="text-sm font-medium text-primary">Created</label>
              <p className="text-secondary text-sm">
                {persona.created_at ? new Date(persona.created_at).toLocaleString() : 'Unknown'}
              </p>
            </div>
            <div>
              <label className="text-sm font-medium text-primary">Updated</label>
              <p className="text-secondary text-sm">
                {persona.updated_at ? new Date(persona.updated_at).toLocaleString() : 'Unknown'}
              </p>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
};