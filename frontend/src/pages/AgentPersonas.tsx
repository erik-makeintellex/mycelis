/**
 * MYCELIS Platform - Agent Personas Management Page
 * Settings page for managing AI Agent Personas with full CRUD operations
 */

import React, { useState, useEffect } from 'react';
import { PlusIcon, CogIcon } from '@heroicons/react/24/outline';
import { AgentPersonaList } from '../components/AgentPersonaList';
import { AgentPersonaForm } from '../components/AgentPersonaForm';
import { AgentPersonaDetails } from '../components/AgentPersonaDetails';
import { ConfirmDialog } from '../components/ConfirmDialog';
import { agentPersonasApi, AgentPersona, AgentPersonaListParams } from '../services/agentPersonas';

export const AgentPersonas: React.FC = () => {
  const [personas, setPersonas] = useState<AgentPersona[]>([]);
  const [selectedPersona, setSelectedPersona] = useState<AgentPersona | null>(null);
  const [isFormOpen, setIsFormOpen] = useState(false);
  const [isDetailsOpen, setIsDetailsOpen] = useState(false);
  const [isDeleteDialogOpen, setIsDeleteDialogOpen] = useState(false);
  const [personaToDelete, setPersonaToDelete] = useState<AgentPersona | null>(null);
  const [isLoading, setIsLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [searchQuery, setSearchQuery] = useState('');
  const [categoryFilter, setCategoryFilter] = useState<string>('');
  const [total, setTotal] = useState(0);

  // Load personas on component mount and when filters change
  useEffect(() => {
    loadPersonas();
  }, [searchQuery, categoryFilter]);

  const loadPersonas = async () => {
    try {
      setIsLoading(true);
      setError(null);

      const params: AgentPersonaListParams = {
        limit: 50,
        offset: 0,
      };

      if (searchQuery.trim()) {
        params.search = searchQuery.trim();
      }

      if (categoryFilter) {
        params.category = categoryFilter;
      }

      const response = await agentPersonasApi.listPersonas(params);
      setPersonas(response.personas);
      setTotal(response.total);
    } catch (err) {
      console.error('Error loading personas:', err);
      setError('Failed to load agent personas. Please try again.');
    } finally {
      setIsLoading(false);
    }
  };

  const handleCreatePersona = () => {
    setSelectedPersona(null);
    setIsFormOpen(true);
  };

  const handleEditPersona = (persona: AgentPersona) => {
    setSelectedPersona(persona);
    setIsFormOpen(true);
  };

  const handleViewPersona = (persona: AgentPersona) => {
    setSelectedPersona(persona);
    setIsDetailsOpen(true);
  };

  const handleDeletePersona = (persona: AgentPersona) => {
    setPersonaToDelete(persona);
    setIsDeleteDialogOpen(true);
  };

  const confirmDelete = async () => {
    if (!personaToDelete) return;

    try {
      await agentPersonasApi.deletePersona(personaToDelete.persona_id);
      await loadPersonas(); // Reload the list
      setIsDeleteDialogOpen(false);
      setPersonaToDelete(null);
    } catch (err) {
      console.error('Error deleting persona:', err);
      setError('Failed to delete persona. Please try again.');
    }
  };

  const handleFormSubmit = async () => {
    setIsFormOpen(false);
    setSelectedPersona(null);
    await loadPersonas(); // Reload the list
  };

  const handleFormCancel = () => {
    setIsFormOpen(false);
    setSelectedPersona(null);
  };

  return (
    <div style={{ maxWidth: '1200px', margin: '0 auto' }}>
      {/* Header Section */}
      <div style={{ marginBottom: '2rem' }}>
        <div style={{ display: 'flex', alignItems: 'center', gap: '1rem', marginBottom: '1rem' }}>
          <CogIcon style={{ width: '2rem', height: '2rem', color: '#00BFFF' }} />
          <div>
            <h1 style={{ fontSize: '2rem', fontWeight: 'bold', color: 'white', margin: 0 }}>
              Agent Personas
            </h1>
            <p style={{ fontSize: '1.125rem', color: '#8FA8CC', margin: 0 }}>
              Configure AI agents with specialized skills and behaviors
            </p>
          </div>
        </div>

        {/* Action Bar */}
        <div style={{ 
          display: 'flex', 
          justifyContent: 'space-between', 
          alignItems: 'center',
          padding: '1rem',
          backgroundColor: '#1A2B47',
          borderRadius: '0.5rem',
          marginBottom: '1rem'
        }}>
          <div style={{ display: 'flex', gap: '1rem', alignItems: 'center' }}>
            {/* Search Input */}
            <input
              type="text"
              placeholder="Search personas..."
              value={searchQuery}
              onChange={(e) => setSearchQuery(e.target.value)}
              style={{
                padding: '0.5rem 1rem',
                borderRadius: '0.375rem',
                border: '1px solid #374151',
                backgroundColor: '#0B1426',
                color: 'white',
                fontSize: '0.875rem',
                width: '250px'
              }}
            />

            {/* Category Filter */}
            <select
              value={categoryFilter}
              onChange={(e) => setCategoryFilter(e.target.value)}
              style={{
                padding: '0.5rem 1rem',
                borderRadius: '0.375rem',
                border: '1px solid #374151',
                backgroundColor: '#0B1426',
                color: 'white',
                fontSize: '0.875rem'
              }}
            >
              <option value="">All Categories</option>
              <option value="financial">Financial</option>
              <option value="research">Research</option>
              <option value="writing">Writing</option>
              <option value="analysis">Analysis</option>
              <option value="creative">Creative</option>
              <option value="technical">Technical</option>
            </select>
          </div>

          {/* Create Button */}
          <button
            onClick={handleCreatePersona}
            style={{
              display: 'flex',
              alignItems: 'center',
              gap: '0.5rem',
              padding: '0.75rem 1.5rem',
              backgroundColor: '#00BFFF',
              color: 'white',
              border: 'none',
              borderRadius: '0.375rem',
              fontSize: '0.875rem',
              fontWeight: '500',
              cursor: 'pointer',
              transition: 'all 0.2s'
            }}
            onMouseOver={(e) => {
              e.currentTarget.style.backgroundColor = '#0099CC';
            }}
            onMouseOut={(e) => {
              e.currentTarget.style.backgroundColor = '#00BFFF';
            }}
          >
            <PlusIcon style={{ width: '1rem', height: '1rem' }} />
            Create Persona
          </button>
        </div>

        {/* Stats Summary */}
        <div style={{ 
          display: 'flex', 
          gap: '1rem',
          marginBottom: '1rem'
        }}>
          <div style={{
            padding: '1rem',
            backgroundColor: '#1A2B47',
            borderRadius: '0.375rem',
            minWidth: '120px'
          }}>
            <div style={{ fontSize: '1.5rem', fontWeight: 'bold', color: '#00BFFF' }}>
              {total}
            </div>
            <div style={{ fontSize: '0.875rem', color: '#8FA8CC' }}>
              Total Personas
            </div>
          </div>
          <div style={{
            padding: '1rem',
            backgroundColor: '#1A2B47',
            borderRadius: '0.375rem',
            minWidth: '120px'
          }}>
            <div style={{ fontSize: '1.5rem', fontWeight: 'bold', color: '#22c55e' }}>
              {personas.filter(p => p.is_active).length}
            </div>
            <div style={{ fontSize: '0.875rem', color: '#8FA8CC' }}>
              Active
            </div>
          </div>
        </div>
      </div>

      {/* Error Message */}
      {error && (
        <div style={{
          padding: '1rem',
          backgroundColor: '#ef4444',
          color: 'white',
          borderRadius: '0.375rem',
          marginBottom: '1rem'
        }}>
          {error}
        </div>
      )}

      {/* Main Content */}
      <AgentPersonaList
        personas={personas}
        isLoading={isLoading}
        onEdit={handleEditPersona}
        onView={handleViewPersona}
        onDelete={handleDeletePersona}
      />

      {/* Form Modal */}
      {isFormOpen && (
        <AgentPersonaForm
          persona={selectedPersona}
          onSubmit={handleFormSubmit}
          onCancel={handleFormCancel}
        />
      )}

      {/* Details Modal */}
      {isDetailsOpen && selectedPersona && (
        <AgentPersonaDetails
          persona={selectedPersona}
          onClose={() => setIsDetailsOpen(false)}
          onEdit={() => {
            setIsDetailsOpen(false);
            handleEditPersona(selectedPersona);
          }}
        />
      )}

      {/* Delete Confirmation Dialog */}
      {isDeleteDialogOpen && personaToDelete && (
        <ConfirmDialog
          title="Delete Agent Persona"
          message={`Are you sure you want to delete "${personaToDelete.name}"? This action cannot be undone.`}
          confirmText="Delete"
          cancelText="Cancel"
          onConfirm={confirmDelete}
          onCancel={() => {
            setIsDeleteDialogOpen(false);
            setPersonaToDelete(null);
          }}
          isDestructive={true}
        />
      )}
    </div>
  );
};