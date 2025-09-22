/**
 * AgentPersonas Page - Prescriptive "Filterable Grid" Implementation
 *
 * Phase 2 Architecture:
 * - Filter Sidebar (Left Panel): Fixed-width w-72 with category checkboxes
 * - Agent Grid (Main Content): Responsive grid with AgentCard components
 * - Clean, spacious, production-quality UI
 */

import React, { useState } from 'react';
import { Plus, Users, X } from 'lucide-react';
import { VerticalFilterSidebar } from '../components/personas/VerticalFilterSidebar';
import { CompactAgentCard, AgentCardProvider, useAgentCardContext } from '../components/ui/CompactAgentCard';
import { CreateAgentModal } from '../components/personas/CreateAgentModal';
import { Button } from '../components/ui/Button';

interface AgentPersona {
  id: string;
  name: string;
  category: string;
  description: string;
  capabilities: string[];
  tools: string[];
  status: string;
  lastUpdated: string;
  backend_connection_id: string;
  provider: string;  // Keep for display purposes until we fully migrate
}

interface CreateAgentData {
  name: string;
  category: string;
  purpose: string;
  backend_connection_id: string;
}

// Mock data with categorized agents
const MOCK_PERSONAS: AgentPersona[] = [
  {
    id: '1',
    name: 'Market Research Analyst',
    category: 'Research & Analysis',
    description: 'Specialized in comprehensive market research, competitive analysis, and industry trend identification',
    capabilities: ['Market analysis', 'Competitive intelligence', 'Data synthesis', 'Trend identification'],
    tools: ['web_search', 'data_analysis', 'market_scanner', 'report_generator'],
    status: 'Active',
    lastUpdated: '2024-01-15T12:00:00Z',
    backend_connection_id: 'default-ollama',
    provider: 'Local Ollama'
  },
  {
    id: '2',
    name: 'Technical Documentation Writer',
    category: 'Content & Documentation',
    description: 'Creates comprehensive technical documentation, API guides, and user manuals',
    capabilities: ['Technical writing', 'API documentation', 'User guides', 'Content structuring'],
    tools: ['write_text_file', 'markdown_processor', 'template_engine', 'version_control'],
    status: 'Active',
    lastUpdated: '2024-01-14T12:00:00Z',
    backend_connection_id: 'default-ollama',
    provider: 'Local Ollama'
  },
  {
    id: '3',
    name: 'Financial Portfolio Analyzer',
    category: 'Financial Analysis',
    description: 'Advanced financial modeling, portfolio optimization, and risk assessment specialist',
    capabilities: ['Portfolio analysis', 'Risk assessment', 'Financial modeling', 'Investment research'],
    tools: ['financial_calculator', 'risk_analyzer', 'portfolio_optimizer', 'market_data'],
    status: 'Active',
    lastUpdated: '2024-01-13T12:00:00Z',
    backend_connection_id: 'default-ollama',
    provider: 'Local Ollama'
  },
  {
    id: '4',
    name: 'Creative Content Generator',
    category: 'Creative Writing',
    description: 'Generates engaging marketing copy, blog posts, and creative content across multiple formats',
    capabilities: ['Creative writing', 'Brand storytelling', 'SEO optimization', 'Multi-format content'],
    tools: ['content_generator', 'seo_analyzer', 'brand_voice', 'style_guide'],
    status: 'Active',
    lastUpdated: '2024-01-12T12:00:00Z',
    backend_connection_id: 'default-ollama',
    provider: 'Local Ollama'
  },
  {
    id: '5',
    name: 'System Troubleshooter',
    category: 'Technical Support',
    description: 'Diagnoses technical issues, provides solutions, and maintains system documentation',
    capabilities: ['System diagnosis', 'Troubleshooting', 'Solution documentation', 'Process optimization'],
    tools: ['system_monitor', 'log_analyzer', 'diagnostic_tools', 'kb_search'],
    status: 'Active',
    lastUpdated: '2024-01-11T12:00:00Z',
    backend_connection_id: 'default-ollama',
    provider: 'Local Ollama'
  },
  {
    id: '6',
    name: 'Data Processing Engine',
    category: 'Data Processing',
    description: 'Handles large-scale data transformation, cleaning, and analysis workflows',
    capabilities: ['Data transformation', 'Quality assessment', 'Batch processing', 'Pipeline automation'],
    tools: ['data_processor', 'quality_checker', 'transformation_engine', 'pipeline_manager'],
    status: 'Active',
    lastUpdated: '2024-01-10T12:00:00Z',
    backend_connection_id: 'default-ollama',
    provider: 'Local Ollama'
  }
];

// Team Builder Panel Component
const TeamBuilderPanel: React.FC = () => {
  const { selectedAgents, clearSelection } = useAgentCardContext();
  const selectedPersonas = MOCK_PERSONAS.filter(p => selectedAgents.has(p.id));

  const handleGoToTeamComposer = () => {
    // Note: In the proper implementation, this would use React Router navigation
    // For now, we'll use window.location as a fallback
    console.log('Selected agents for team building:', selectedPersonas.map(p => p.name));
    clearSelection();
    alert('Navigate to Team Composer to create teams and add these agents!');
    // TODO: Implement proper navigation when routing is available
    // Example: navigate('/team-composer');
  };

  if (selectedAgents.size === 0) return null;

  return (
    <div style={{
      position: 'fixed',
      bottom: '24px',
      right: '24px',
      width: '360px',
      backgroundColor: '#0B1426',
      border: '2px solid rgba(59, 130, 246, 0.5)',
      borderRadius: '12px',
      padding: '20px',
      zIndex: 1000,
      boxShadow: '0 8px 32px rgba(0, 0, 0, 0.3)'
    }}>
      <div className="flex items-center justify-between mb-4">
        <h3 className="text-text-primary font-bold text-base">Agent Selection</h3>
        <button
          onClick={clearSelection}
          className="text-gray-400 hover:text-white"
        >
          <X className="w-4 h-4" />
        </button>
      </div>

      <div className="mb-4">
        <div className="text-sm text-text-tertiary mb-3">
          {selectedAgents.size} agent{selectedAgents.size !== 1 ? 's' : ''} selected for team building
        </div>
        <div className="space-y-2 max-h-32 overflow-y-auto">
          {selectedPersonas.map(persona => (
            <div key={persona.id} className="text-sm text-text-secondary truncate bg-navy-medium/30 rounded px-2 py-1">
              • {persona.name}
            </div>
          ))}
        </div>
      </div>

      <Button
        onClick={handleGoToTeamComposer}
        className="w-full flex items-center justify-center gap-2 mb-4"
        size="sm"
      >
        <Users className="w-4 h-4" />
        Go to Team Composer
      </Button>

      <div style={{
        backgroundColor: 'rgba(0, 191, 255, 0.1)',
        border: '1px solid rgba(0, 191, 255, 0.2)',
        borderRadius: '8px',
        padding: '12px'
      }}>
        <p style={{
          fontSize: '12px',
          color: '#00BFFF',
          margin: 0,
          lineHeight: '1.4'
        }}>
          <strong>Note:</strong> Use the Team Composer to create teams first, then add your selected agents to them.
        </p>
      </div>
    </div>
  );
};

const AgentPersonasContent: React.FC = () => {
  const [selectedCategories, setSelectedCategories] = useState<string[]>(['all']);
  const [selectedProviders, setSelectedProviders] = useState<string[]>(['all']);
  const [isCreateModalOpen, setIsCreateModalOpen] = useState(false);
  const [editingAgent, setEditingAgent] = useState<AgentPersona | null>(null);


  // Filter personas based on selected categories and providers
  const filteredPersonas = MOCK_PERSONAS.filter(persona => {
    const categoryMatch = selectedCategories.includes('all') || selectedCategories.length === 0 || selectedCategories.includes(persona.category);
    const providerMatch = selectedProviders.includes('all') || selectedProviders.length === 0 || selectedProviders.includes(persona.provider);
    return categoryMatch && providerMatch;
  });

  const handleCategoryToggle = (category: string) => {
    if (category === 'all') {
      // If "All" is currently selected, uncheck it and clear all selections
      // If "All" is not selected, select it and clear individual selections
      if (selectedCategories.includes('all')) {
        setSelectedCategories([]);
      } else {
        setSelectedCategories(['all']);
      }
    } else {
      setSelectedCategories(prev => {
        // Remove 'all' from selection when selecting individual categories
        const filtered = prev.filter(cat => cat !== 'all');

        if (filtered.includes(category)) {
          // Remove this category
          const newCategories = filtered.filter(cat => cat !== category);
          // If no categories left, default back to 'all'
          return newCategories.length === 0 ? ['all'] : newCategories;
        } else {
          // Add this category
          return [...filtered, category];
        }
      });
    }
  };

  const handleProviderToggle = (provider: string) => {
    if (provider === 'all') {
      // If "All" is currently selected, uncheck it and clear all selections
      // If "All" is not selected, select it and clear individual selections
      if (selectedProviders.includes('all')) {
        setSelectedProviders([]);
      } else {
        setSelectedProviders(['all']);
      }
    } else {
      setSelectedProviders(prev => {
        // Remove 'all' from selection when selecting individual providers
        const filtered = prev.filter(prov => prov !== 'all');

        if (filtered.includes(provider)) {
          // Remove this provider
          const newProviders = filtered.filter(prov => prov !== provider);
          // If no providers left, default back to 'all'
          return newProviders.length === 0 ? ['all'] : newProviders;
        } else {
          // Add this provider
          return [...filtered, provider];
        }
      });
    }
  };

  const handleCreateAgent = async (agentData: CreateAgentData) => {
    // TODO: Integrate with backend API
    console.log('Creating agent:', agentData);
    await new Promise(resolve => setTimeout(resolve, 2000));
  };

  const handleEditAgent = (agentId: string) => {
    const agent = MOCK_PERSONAS.find(p => p.id === agentId);
    if (agent) {
      setEditingAgent(agent);
      setIsCreateModalOpen(true);
    }
  };

  const handleUpdateAgent = async (agentData: any) => {
    // TODO: Integrate with backend API
    console.log('Updating agent:', agentData);

    // Simulate API call
    await new Promise(resolve => setTimeout(resolve, 1000));

    // For now, just close the modal and show success
    setIsCreateModalOpen(false);
    setEditingAgent(null);
    alert(`Agent "${agentData.name}" updated successfully!`);
  };

  return (
    <div style={{ display: 'flex', minHeight: '100vh', width: '100%', position: 'relative' }}>
      {/* Filter Sidebar (Next to main navigation) */}
      <div style={{
        width: '256px',
        backgroundColor: '#1A2B47',
        borderRight: '1px solid #374151',
        flexShrink: 0,
        height: '100vh'
      }}>
        <VerticalFilterSidebar
          selectedCategories={selectedCategories}
          selectedProviders={selectedProviders}
          onCategoryToggle={handleCategoryToggle}
          onProviderToggle={handleProviderToggle}
        />
      </div>

      {/* Main Content Area */}
      <div style={{
        flex: 1,
        display: 'flex',
        flexDirection: 'column',
        height: '100vh',
        overflow: 'hidden',
        transform: isCreateModalOpen ? 'translateX(-600px)' : 'translateX(0)',
        transition: 'transform 0.3s ease-in-out'
      }}>
        {/* Header */}
        <div className="bg-navy-medium border-b border-gray-700 p-6">
          <div className="flex items-center justify-between">
            <div>
              <h1 className="text-2xl font-bold text-text-primary">
                Agent Persona Library
              </h1>
              <p className="text-text-secondary mt-1">
                {filteredPersonas.length} agent{filteredPersonas.length !== 1 ? 's' : ''} available
                {!selectedCategories.includes('all') && selectedCategories.length > 0 && (
                  <span> • {selectedCategories.length} categor{selectedCategories.length !== 1 ? 'ies' : 'y'} selected</span>
                )}
                {!selectedProviders.includes('all') && selectedProviders.length > 0 && (
                  <span> • {selectedProviders.length} provider{selectedProviders.length !== 1 ? 's' : ''} selected</span>
                )}
              </p>
            </div>
            <Button
              onClick={() => setIsCreateModalOpen(true)}
              className="flex items-center space-x-2"
            >
              <Plus className="h-4 w-4" />
              <span>Create New Agent</span>
            </Button>
          </div>
        </div>

        {/* Agent List (Vertical Layout) */}
        <div style={{
          flex: 1,
          overflowY: 'auto',
          padding: '24px'
        }}>
          {filteredPersonas.length > 0 ? (
            <div style={{
              display: 'flex',
              flexDirection: 'column',
              gap: '16px',
              alignItems: 'stretch'
            }}>
              {filteredPersonas.map((persona) => (
                <CompactAgentCard
                  key={persona.id}
                  persona={persona}
                  variant="library"
                  onEdit={handleEditAgent}
                />
              ))}
            </div>
          ) : (
            <div className="flex flex-col items-center justify-center h-64 text-center">
              <div className="mb-4 p-4 rounded-full bg-navy-medium border border-gray-700">
                <Plus className="h-12 w-12 text-text-tertiary" />
              </div>
              <h3 className="text-lg font-semibold text-text-primary mb-2">
                No agents found
              </h3>
              <p className="text-text-secondary mb-4">
                No agents match the selected filters.
              </p>
              <Button onClick={() => {
                setSelectedCategories(['all']);
                setSelectedProviders(['all']);
              }}>
                Show All Agents
              </Button>
            </div>
          )}
        </div>
      </div>

      {/* Create Agent Slide-out Panel */}
      <div style={{
        position: 'fixed',
        top: 0,
        right: isCreateModalOpen ? '0' : '-700px',
        width: '700px',
        height: '100vh',
        backgroundColor: '#0B1426',
        borderLeft: '1px solid #374151',
        transition: 'right 0.3s ease-in-out',
        zIndex: 50,
        display: 'flex',
        flexDirection: 'column',
        boxShadow: isCreateModalOpen ? '-10px 0 30px rgba(0, 0, 0, 0.3)' : 'none'
      }}>
        <CreateAgentModal
          isOpen={isCreateModalOpen}
          onClose={() => {
            setIsCreateModalOpen(false);
            setEditingAgent(null);
          }}
          onCreateAgent={handleCreateAgent}
          editingAgent={editingAgent}
          onUpdateAgent={handleUpdateAgent}
        />
      </div>


      {/* Team Builder Panel */}
      <TeamBuilderPanel />

      {/* Backdrop */}
      {isCreateModalOpen && (
        <div
          style={{
            position: 'fixed',
            top: 0,
            left: 0,
            right: 0,
            bottom: 0,
            backgroundColor: 'rgba(0, 0, 0, 0.3)',
            zIndex: 40
          }}
          onClick={() => {
            setIsCreateModalOpen(false);
            setEditingAgent(null);
          }}
        />
      )}
    </div>
  );
};

export const AgentPersonasPage: React.FC = () => {
  return (
    <AgentCardProvider>
      <AgentPersonasContent />
    </AgentCardProvider>
  );
};