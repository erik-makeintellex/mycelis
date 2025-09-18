/**
 * MYCELIS Platform - Tools Manager Component
 * Manages allowed tools for agent personas
 */

import React, { useState } from 'react';
import { PlusIcon, XCircleIcon } from '@heroicons/react/24/outline';

interface ToolsManagerProps {
  allowedTools: string[];
  onToolsChange: (tools: string[]) => void;
}

export const ToolsManager: React.FC<ToolsManagerProps> = ({
  allowedTools,
  onToolsChange,
}) => {
  const [newTool, setNewTool] = useState('');

  const handleAddTool = () => {
    if (newTool.trim() && !allowedTools.includes(newTool.trim())) {
      onToolsChange([...allowedTools, newTool.trim()]);
      setNewTool('');
    }
  };

  const handleRemoveTool = (toolToRemove: string) => {
    onToolsChange(allowedTools.filter(tool => tool !== toolToRemove));
  };

  const labelStyle = {
    display: 'block',
    fontSize: '0.875rem',
    fontWeight: '500',
    color: 'white',
    marginBottom: '0.5rem'
  };

  return (
    <div style={{ marginBottom: '1rem' }}>
      <label style={labelStyle}>Allowed Tools</label>
      
      {/* Add Tool Input */}
      <div style={{ display: 'flex', gap: '0.5rem', marginBottom: '0.5rem' }}>
        <input
          type="text"
          value={newTool}
          onChange={(e) => setNewTool(e.target.value)}
          onKeyPress={(e) => e.key === 'Enter' && (e.preventDefault(), handleAddTool())}
          style={{
            flex: 1,
            padding: '0.5rem',
            borderRadius: '0.375rem',
            border: '1px solid #374151',
            backgroundColor: '#0B1426',
            color: 'white',
            fontSize: '0.875rem'
          }}
          placeholder="Enter tool name"
        />
        <button
          type="button"
          onClick={handleAddTool}
          style={{
            padding: '0.5rem',
            backgroundColor: '#00BFFF',
            color: 'white',
            border: 'none',
            borderRadius: '0.375rem',
            cursor: 'pointer'
          }}
        >
          <PlusIcon className="w-4 h-4" style={{ width: '16px', height: '16px', minWidth: '16px', minHeight: '16px' }} />
        </button>
      </div>

      {/* Tools List */}
      {allowedTools.length > 0 && (
        <div style={{ display: 'flex', flexWrap: 'wrap', gap: '0.5rem' }}>
          {allowedTools.map(tool => (
            <span
              key={tool}
              style={{
                display: 'flex',
                alignItems: 'center',
                gap: '0.25rem',
                padding: '0.25rem 0.5rem',
                backgroundColor: '#374151',
                color: 'white',
                borderRadius: '0.25rem',
                fontSize: '0.75rem'
              }}
            >
              {tool}
              <button
                type="button"
                onClick={() => handleRemoveTool(tool)}
                style={{
                  backgroundColor: 'transparent',
                  border: 'none',
                  color: '#ef4444',
                  cursor: 'pointer',
                  padding: 0
                }}
              >
                <XCircleIcon className="w-3 h-3" style={{ width: '12px', height: '12px', minWidth: '12px', minHeight: '12px' }} />
              </button>
            </span>
          ))}
        </div>
      )}
    </div>
  );
};