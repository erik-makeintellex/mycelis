/**
 * Team Deployment Form Component
 * Form for deploying new Executive Briefing Teams
 */

import React, { useState } from 'react';
import { Loader2, Users } from 'lucide-react';

interface TeamDeploymentFormProps {
  onSubmit: (data: any) => Promise<void>;
  isLoading: boolean;
}

export const TeamDeploymentForm: React.FC<TeamDeploymentFormProps> = ({
  onSubmit,
  isLoading
}) => {
  const [formData, setFormData] = useState({
    name: '',
    description: '',
    configuration: {}
  });

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    if (isLoading) return;

    await onSubmit({
      ...formData,
      configuration: {
        team_size: 3,
        specializations: ['research', 'analysis', 'writing']
      }
    });
  };

  const handleChange = (field: string, value: string) => {
    setFormData(prev => ({ ...prev, [field]: value }));
  };

  const formStyle = {
    display: 'flex',
    flexDirection: 'column' as const,
    gap: '1.5rem'
  };


  const inputStyle = {
    width: '100%',
    padding: '0.75rem',
    backgroundColor: '#0D1A2E',
    border: '1px solid rgba(0, 191, 255, 0.3)',
    borderRadius: '0.5rem',
    color: 'white',
    fontSize: '1.125rem'
  };

  const labelStyle = {
    display: 'block',
    fontSize: '1.125rem',
    fontWeight: '500',
    color: 'white',
    marginBottom: '0.5rem'
  };

  return (
    <form onSubmit={handleSubmit} style={formStyle}>
      {/* Team Name */}
      <div>
        <label htmlFor="name" style={labelStyle}>
          Team Name *
        </label>
        <input
          type="text"
          id="name"
          value={formData.name}
          onChange={(e) => handleChange('name', e.target.value)}
          style={inputStyle}
          placeholder="e.g., Executive Briefing Team Alpha"
          required
        />
      </div>

      {/* Description */}
      <div>
        <label htmlFor="description" style={labelStyle}>
          Description
        </label>
        <textarea
          id="description"
          value={formData.description}
          onChange={(e) => handleChange('description', e.target.value)}
          rows={3}
          style={{
            ...inputStyle,
            resize: 'vertical' as const,
            minHeight: '4rem'
          }}
          placeholder="Describe the purpose and objectives of this team..."
        />
      </div>


      {/* Team Configuration Preview */}
      <div style={{
        backgroundColor: 'rgba(13, 26, 46, 0.5)',
        borderRadius: '0.5rem',
        padding: '1rem'
      }}>
        <h4 style={{
          fontSize: '1.125rem',
          fontWeight: '500',
          color: 'white',
          marginBottom: '0.5rem'
        }}>Team Configuration</h4>
        <div style={{ fontSize: '1rem', color: '#8FA8CC' }}>
          <div style={{ display: 'flex', justifyContent: 'space-between', marginBottom: '0.25rem' }}>
            <span>Team Size:</span>
            <span>3 Agents</span>
          </div>
          <div style={{ display: 'flex', justifyContent: 'space-between', marginBottom: '0.25rem' }}>
            <span>Specializations:</span>
            <span>Research, Analysis, Writing</span>
          </div>
          <div style={{ display: 'flex', justifyContent: 'space-between' }}>
            <span>Configuration:</span>
            <span>Managed by Agent Personas</span>
          </div>
        </div>
      </div>

      {/* Submit Button */}
      <button
        type="submit"
        disabled={isLoading || !formData.name}
        style={{
          width: '100%',
          padding: '0.75rem 1.5rem',
          backgroundColor: isLoading || !formData.name ? '#666' : '#00BFFF',
          color: isLoading || !formData.name ? '#ccc' : '#0D1A2E',
          border: 'none',
          borderRadius: '0.5rem',
          fontSize: '1.125rem',
          fontWeight: '500',
          cursor: isLoading || !formData.name ? 'not-allowed' : 'pointer',
          display: 'flex',
          alignItems: 'center',
          justifyContent: 'center',
          gap: '0.5rem'
        }}
      >
        {isLoading ? (
          <>
            <Loader2 size={16} style={{ animation: 'spin 1s linear infinite' }} />
            Deploying Team...
          </>
        ) : (
          <>
            <Users size={16} />
            Deploy Executive Briefing Team
          </>
        )}
      </button>

      {/* Deployment Note */}
      <div style={{
        backgroundColor: 'rgba(0, 191, 255, 0.1)',
        border: '1px solid rgba(0, 191, 255, 0.2)',
        borderRadius: '0.5rem',
        padding: '1rem'
      }}>
        <p style={{
          fontSize: '1.125rem',
          color: '#00BFFF',
          margin: 0
        }}>
          <strong>Note:</strong> Team deployment typically takes 30-60 seconds. 
          The team will appear in the Teams tab once deployment is complete and agents are initialized.
        </p>
      </div>
    </form>
  );
};