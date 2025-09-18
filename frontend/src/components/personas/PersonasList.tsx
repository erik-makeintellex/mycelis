/**
 * Grid layout component for displaying agent personas with loading and error states.
 *
 * Manages the display of persona cards in a responsive grid layout, handling
 * loading states, error conditions, and empty states. Integrates with persona
 * management actions and provides consistent layout behavior across different
 * screen sizes and data conditions.
 *
 * @param personas - Array of agent personas to display
 * @param isLoading - Whether personas are currently being loaded
 * @param error - Error message if loading failed
 * @param onSelectPersona - Callback when a persona is selected for details
 * @param onCreateNew - Callback for creating new persona
 * @param onRetry - Callback to retry loading personas
 * @returns {JSX.Element} Complete personas grid with state management
 */

import React from 'react';
import {
  PlusIcon,
  ExclamationTriangleIcon,
  CpuChipIcon,
  ClockIcon
} from '@heroicons/react/24/outline';
import { PersonaCard } from './PersonaCard';
import { type AgentPersona } from '../../services/agentPersonas';

interface PersonasListProps {
  personas: AgentPersona[];
  isLoading: boolean;
  error: string | null;
  onSelectPersona: (persona: AgentPersona) => void;
  onCreateNew: () => void;
  onRetry: () => void;
}

export const PersonasList: React.FC<PersonasListProps> = ({
  personas,
  isLoading,
  error,
  onSelectPersona,
  onCreateNew,
  onRetry
}) => {
  // Loading State
  if (isLoading) {
    return (
      <div className="max-w-6xl mx-auto">
        <div className="flex items-center justify-center py-20">
          <div className="flex items-center gap-3 text-blue-electric">
            <ClockIcon className="w-8 h-8 animate-pulse" style={{ width: '32px', height: '32px', minWidth: '32px', minHeight: '32px' }} />
            <span className="text-lg">Loading AI Agent Personas...</span>
          </div>
        </div>
      </div>
    );
  }

  // Error State
  if (error) {
    return (
      <div className="card text-center py-12">
        <div className="w-16 h-16 rounded-full bg-red-500/10 flex items-center justify-center mx-auto mb-4">
          <ExclamationTriangleIcon className="w-8 h-8 text-red-400" style={{ width: '32px', height: '32px', minWidth: '32px', minHeight: '32px' }} />
        </div>
        <h3 className="text-lg font-medium text-primary mb-2">Error Loading Personas</h3>
        <p className="text-secondary mb-6">{error}</p>
        <button onClick={onRetry} className="btn btn-secondary">
          Try Again
        </button>
      </div>
    );
  }

  // Empty State
  if (personas.length === 0) {
    return (
      <div className="card text-center py-12">
        <div className="w-16 h-16 rounded-full bg-blue-electric/10 flex items-center justify-center mx-auto mb-4">
          <CpuChipIcon className="w-8 h-8 text-blue-electric" style={{ width: '32px', height: '32px', minWidth: '32px', minHeight: '32px' }} />
        </div>
        <h3 className="text-lg font-medium text-primary mb-2">No Agent Personas Found</h3>
        <p className="text-secondary mb-6">Create your first AI agent persona to get started</p>
        <button className="btn btn-primary" onClick={onCreateNew}>
          <PlusIcon className="w-4 h-4" style={{ width: '16px', height: '16px', minWidth: '16px', minHeight: '16px' }} />
          Create First Agent
        </button>
      </div>
    );
  }

  // Personas Grid
  return (
    <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
      {personas.map((persona) => (
        <PersonaCard
          key={persona.persona_id}
          persona={persona}
          onSelect={onSelectPersona}
        />
      ))}
    </div>
  );
};