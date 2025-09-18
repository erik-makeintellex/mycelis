/**
 * MYCELIS Platform - Persona Configuration Info Component
 * Displays AI model configuration and tools for agent personas
 */

import React from 'react';
import { CpuChipIcon, WrenchScrewdriverIcon } from '@heroicons/react/24/outline';

interface PersonaConfigInfoProps {
  defaultProvider: string;
  defaultModel: string;
  allowedTools: string[];
}

export const PersonaConfigInfo: React.FC<PersonaConfigInfoProps> = ({
  defaultProvider,
  defaultModel,
  allowedTools,
}) => {
  return (
    <div style={{ 
      display: 'grid', 
      gridTemplateColumns: '1fr 1fr', 
      gap: '1.5rem', 
      marginBottom: '1.5rem' 
    }}>
      {/* AI Model */}
      <div>
        <h3 style={{
          fontSize: '1rem',
          fontWeight: '600',
          color: 'white',
          marginBottom: '0.75rem',
          display: 'flex',
          alignItems: 'center',
          gap: '0.5rem'
        }}>
          <CpuChipIcon className="w-4 h-4" style={{ width: '16px', height: '16px', minWidth: '16px', minHeight: '16px' }} />
          AI Model
        </h3>
        <div style={{
          padding: '1rem',
          backgroundColor: '#0B1426',
          borderRadius: '0.375rem',
          border: '1px solid #374151'
        }}>
          <div style={{ marginBottom: '0.5rem' }}>
            <span style={{ color: '#8FA8CC', fontSize: '0.75rem' }}>Provider:</span>
            <div style={{ color: 'white', fontSize: '0.875rem', textTransform: 'capitalize' }}>
              {defaultProvider}
            </div>
          </div>
          <div>
            <span style={{ color: '#8FA8CC', fontSize: '0.75rem' }}>Model:</span>
            <div style={{ color: 'white', fontSize: '0.875rem' }}>
              {defaultModel}
            </div>
          </div>
        </div>
      </div>

      {/* Tools */}
      <div>
        <h3 style={{
          fontSize: '1rem',
          fontWeight: '600',
          color: 'white',
          marginBottom: '0.75rem',
          display: 'flex',
          alignItems: 'center',
          gap: '0.5rem'
        }}>
          <WrenchScrewdriverIcon className="w-4 h-4" style={{ width: '16px', height: '16px', minWidth: '16px', minHeight: '16px' }} />
          Allowed Tools ({allowedTools.length})
        </h3>
        <div style={{
          padding: '1rem',
          backgroundColor: '#0B1426',
          borderRadius: '0.375rem',
          border: '1px solid #374151',
          minHeight: '80px'
        }}>
          {allowedTools.length > 0 ? (
            <div style={{ display: 'flex', flexWrap: 'wrap', gap: '0.5rem' }}>
              {allowedTools.map(tool => (
                <span
                  key={tool}
                  style={{
                    padding: '0.25rem 0.5rem',
                    backgroundColor: '#374151',
                    color: 'white',
                    borderRadius: '0.25rem',
                    fontSize: '0.75rem'
                  }}
                >
                  {tool}
                </span>
              ))}
            </div>
          ) : (
            <div style={{ 
              color: '#6b7280', 
              fontSize: '0.875rem',
              fontStyle: 'italic' 
            }}>
              No tools configured
            </div>
          )}
        </div>
      </div>
    </div>
  );
};