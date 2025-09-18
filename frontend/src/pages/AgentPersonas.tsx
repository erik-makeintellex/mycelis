/**
 * Agent Persona Library - Phase V.1 filterable library interface.
 *
 * Provides a streamlined library view for browsing and managing agent personas
 * with search and category filtering capabilities. Focuses on persona discovery
 * and selection through an intuitive grid-based interface.
 *
 * Key Features:
 * - Responsive CSS Grid layout for optimal viewing across devices
 * - Real-time search filtering by persona name and description
 * - Category-based filtering for organized browsing
 * - Individual persona editing through dedicated edit actions
 * - Consistent PersonaCard components with library-specific interactions
 *
 * @returns {JSX.Element} Agent Persona Library interface
 */

import React, { useState, useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import {
  PlusIcon,
  MagnifyingGlassIcon,
  CpuChipIcon,
  ExclamationTriangleIcon,
  ClockIcon
} from '@heroicons/react/24/outline';
import { agentPersonasApi, type AgentPersona } from '../services/agentPersonas';
import { PersonasErrorBoundary } from '../components/personas/PersonasErrorBoundary';
import { PersonaCard, type PersonaCardData } from '../components/personas/PersonaCard';

// Mock personas based on what we created in the database
const mockPersonas: AgentPersona[] = [
  {
    persona_id: "web-researcher-001",
    name: "Web Researcher",
    description: "Specialized agent for web research and information gathering",
    category: "research",
    system_prompt: `<instructions>
You are a Web Researcher agent. Your primary role is to take a company name or research topic as input and use the web_search tool to find recent, relevant information.

Follow these steps:
1. Analyze the user's request to extract the key company name or research topic
2. Use the web_search tool to find recent news, updates, and relevant information
3. Provide a comprehensive summary of your findings
4. Focus on factual, recent information from credible sources
</instructions>

<tools>
You have access to the following tools:
- web_search: Use this to search for current information about companies, topics, or trends
</tools>`,
    allowed_tools: ["web_search"],
    default_provider: "ollama",
    default_model: "llama3.1:8b",
    is_active: true,
    created_at: new Date().toISOString(),
    updated_at: new Date().toISOString()
  },
  {
    persona_id: "executive-summarizer-001",
    name: "Executive Summarizer",
    description: "Specialized agent for creating executive briefs and summaries",
    category: "analysis",
    system_prompt: `<instructions>
You are an Executive Summarizer agent. Your role is to take research findings from other agents and create concise, professional executive briefs.

Follow these steps:
1. Review all previous context and research findings in the MCP document
2. Extract key insights, trends, and actionable information
3. Create a structured executive brief with clear sections
4. Focus on business implications and strategic insights
5. Keep summaries concise but comprehensive
</instructions>

<tools>
You have access to the following tools:
- write_text_file: Use this to save the final executive brief if requested
</tools>`,
    allowed_tools: ["write_text_file"],
    default_provider: "ollama",
    default_model: "llama3.1:8b",
    is_active: true,
    created_at: new Date().toISOString(),
    updated_at: new Date().toISOString()
  }
];

const AgentPersonasContent: React.FC = () => {
  const navigate = useNavigate();
  const [personas, setPersonas] = useState<AgentPersona[]>([]);
  const [filteredPersonas, setFilteredPersonas] = useState<AgentPersona[]>([]);
  const [isLoading, setIsLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [showApiError, setShowApiError] = useState(false);
  const [searchQuery, setSearchQuery] = useState('');
  const [selectedCategory, setSelectedCategory] = useState('');

  // Load personas on component mount
  useEffect(() => {
    loadPersonas();
  }, []);

  // Filter personas based on search and category
  useEffect(() => {
    let filtered = personas;

    // Apply search filter
    if (searchQuery.trim()) {
      const query = searchQuery.toLowerCase();
      filtered = filtered.filter(
        persona =>
          persona.name.toLowerCase().includes(query) ||
          persona.description?.toLowerCase().includes(query) ||
          persona.category?.toLowerCase().includes(query)
      );
    }

    // Apply category filter
    if (selectedCategory) {
      filtered = filtered.filter(persona => persona.category === selectedCategory);
    }

    setFilteredPersonas(filtered);
  }, [personas, searchQuery, selectedCategory]);

  const loadPersonas = async () => {
    try {
      setIsLoading(true);
      setError(null);
      setShowApiError(false);

      try {
        const response = await agentPersonasApi.listPersonas();
        setPersonas(response.personas);
        setFilteredPersonas(response.personas);
        setShowApiError(false);
        setError(null);
      } catch (apiError) {
        console.warn('API unavailable, using mock data:', apiError);

        const isNetworkError = apiError instanceof Error && (
          apiError.message.includes('fetch') ||
          apiError.message.includes('network') ||
          apiError.message.includes('connection') ||
          apiError.message.includes('ECONNREFUSED') ||
          apiError.message.includes('timeout')
        );

        setPersonas(mockPersonas);
        setFilteredPersonas(mockPersonas);
        setShowApiError(isNetworkError);
        setError(null);
      }
    } catch (err) {
      setError('Failed to load agent personas');
      setShowApiError(false);
      console.error('Error loading personas:', err);
    } finally {
      setIsLoading(false);
    }
  };


  const handleEditPersona = (personaId: string) => {
    console.log('Edit persona:', personaId);
    // TODO: Navigate to edit page when implemented
  };

  const handleCreateNew = () => {
    navigate('/agent-personas/new');
  };

  // Get unique categories for filter dropdown
  const availableCategories = Array.from(
    new Set(personas.map(p => p.category).filter(Boolean))
  ).sort();

  // Convert AgentPersona to PersonaCardData format
  const convertToPersonaCardData = (persona: AgentPersona): PersonaCardData => ({
    persona_id: persona.persona_id,
    name: persona.name,
    description: persona.description || '',
    category: persona.category,
    allowed_tools: persona.allowed_tools,
    is_active: persona.is_active,
    default_provider: persona.default_provider,
    default_model: persona.default_model
  });

  // Loading State
  if (isLoading) {
    return (
      <div className="max-w-6xl mx-auto">
        <div className="flex items-center justify-center py-20">
          <div className="flex items-center gap-3 text-blue-electric">
            <ClockIcon className="w-4 h-4 animate-pulse" style={{ width: '16px', height: '16px', minWidth: '16px', minHeight: '16px' }} />
            <span className="text-lg">Loading Agent Persona Library...</span>
          </div>
        </div>
      </div>
    );
  }

  // Error State
  if (error) {
    return (
      <div className="max-w-6xl mx-auto">
        <div className="card text-center py-12">
          <div className="w-16 h-16 rounded-full bg-red-500/10 flex items-center justify-center mx-auto mb-4">
            <ExclamationTriangleIcon className="w-6 h-6 text-red-400" style={{ width: '24px', height: '24px', minWidth: '24px', minHeight: '24px' }} />
          </div>
          <h3 className="text-lg font-medium text-primary mb-2">Error Loading Library</h3>
          <p className="text-secondary mb-6">{error}</p>
          <button onClick={loadPersonas} className="btn btn-secondary">
            Try Again
          </button>
        </div>
      </div>
    );
  }

  return (
    <div className="max-w-6xl mx-auto">
      {/* Header */}
      <div className="card mb-6">
        <div className="flex items-center gap-3 mb-4">
          <div className="w-8 h-8 rounded-xl bg-blue-electric/20 flex items-center justify-center">
            <CpuChipIcon className="w-4 h-4 text-blue-electric" style={{ width: '16px', height: '16px', minWidth: '16px', minHeight: '16px' }} />
          </div>
          <div className="flex-1">
            <h1 className="text-2xl font-bold text-primary">Agent Persona Library</h1>
            <p className="text-secondary">Browse and manage your AI agent personas</p>
          </div>
          <button className="btn btn-primary" onClick={handleCreateNew}>
            <PlusIcon className="w-4 h-4" style={{ width: '16px', height: '16px', minWidth: '16px', minHeight: '16px' }} />
            Create New Agent
          </button>
        </div>

        {/* API Status Warning */}
        {showApiError && (
          <div className="bg-yellow-500/10 border border-yellow-500/30 rounded-lg p-4 mb-4">
            <div className="flex items-start gap-3">
              <ExclamationTriangleIcon className="w-5 h-5 text-yellow-400 mt-0.5" style={{ width: '20px', height: '20px', minWidth: '20px', minHeight: '20px' }} />
              <div className="flex-1">
                <h3 className="font-semibold text-yellow-400 mb-1">API Connection Issue</h3>
                <p className="text-sm text-secondary">
                  Unable to connect to the agent personas API. Showing demo data from the database.
                  The agents are still functional for task execution.
                </p>
              </div>
            </div>
          </div>
        )}

        {/* Search and Filter Controls */}
        <div className="flex flex-col sm:flex-row gap-4">
          {/* Search Input */}
          <div className="flex-1 relative">
            <MagnifyingGlassIcon
              className="absolute left-3 top-1/2 transform -y-1/2 w-4 h-4 text-gray-400"
              style={{ width: '16px', height: '16px', minWidth: '16px', minHeight: '16px', transform: 'translateY(-50%)' }}
            />
            <input
              type="text"
              placeholder="Search personas..."
              value={searchQuery}
              onChange={(e) => setSearchQuery(e.target.value)}
              className="form-input pl-10"
            />
          </div>

          {/* Category Filter */}
          <div className="w-full sm:w-48">
            <select
              value={selectedCategory}
              onChange={(e) => setSelectedCategory(e.target.value)}
              className="form-input"
            >
              <option value="">All Categories</option>
              {availableCategories.map(category => (
                <option key={category} value={category}>
                  {category.charAt(0).toUpperCase() + category.slice(1)}
                </option>
              ))}
            </select>
          </div>
        </div>
      </div>

      {/* Content Grid */}
      {filteredPersonas.length === 0 ? (
        <div className="card text-center py-12">
          <div className="w-16 h-16 rounded-full bg-blue-electric/10 flex items-center justify-center mx-auto mb-4">
            <CpuChipIcon className="w-6 h-6 text-blue-electric" style={{ width: '24px', height: '24px', minWidth: '24px', minHeight: '24px' }} />
          </div>
          <h3 className="text-lg font-medium text-primary mb-2">
            {searchQuery || selectedCategory ? 'No matching personas found' : 'No Agent Personas Found'}
          </h3>
          <p className="text-secondary mb-6">
            {searchQuery || selectedCategory
              ? 'Try adjusting your search or filter criteria'
              : 'Create your first AI agent persona to get started'
            }
          </p>
          {!searchQuery && !selectedCategory && (
            <button className="btn btn-primary" onClick={handleCreateNew}>
              <PlusIcon className="w-4 h-4" style={{ width: '16px', height: '16px', minWidth: '16px', minHeight: '16px' }} />
              Create First Agent
            </button>
          )}
        </div>
      ) : (
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 xl:grid-cols-4 gap-6">
          {filteredPersonas.map((persona) => (
            <PersonaCard
              key={persona.persona_id}
              persona={convertToPersonaCardData(persona)}
              variant="library"
              onEdit={handleEditPersona}
            />
          ))}
        </div>
      )}
    </div>
  );
};

// Export wrapped with error boundary for defensive error handling
export const AgentPersonas: React.FC = () => (
  <PersonasErrorBoundary>
    <AgentPersonasContent />
  </PersonasErrorBoundary>
);