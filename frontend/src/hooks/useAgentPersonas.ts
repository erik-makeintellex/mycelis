/**
 * Hook for managing agent personas data fetching and state.
 * Prepared for backend API integration with mock data fallback.
 */

import { useState, useEffect, useCallback } from 'react';
import {
  AgentPersona,
  AgentPersonaFilters,
  CreateAgentRequest,
  CreateAgentResponse
} from '../types/agent-personas';

// Enhanced mock data for demonstration
const mockPersonas: AgentPersona[] = [
  {
    id: '1',
    name: 'Web Researcher',
    category: 'Research',
    description: 'Specialized agent for comprehensive web research and competitive intelligence gathering',
    capabilities: ['Real-time web scraping', 'Competitive analysis', 'Market research', 'Source verification', 'Data synthesis'],
    tools: ['web_search', 'data_analysis', 'content_extraction', 'url_scraper'],
    status: 'Active',
    lastUpdated: '2024-01-15T12:00:00Z',
    isCustom: false
  },
  {
    id: '2',
    name: 'Executive Summarizer',
    category: 'Content',
    description: 'Creates concise, executive-level summaries and strategic briefs from complex documents',
    capabilities: ['Document synthesis', 'Key insight extraction', 'Executive formatting', 'Multi-source analysis'],
    tools: ['write_text', 'summarization', 'report_generation', 'document_parser'],
    status: 'Active',
    lastUpdated: '2024-01-14T12:00:00Z',
    isCustom: false
  },
  {
    id: '3',
    name: 'Data Analyst',
    category: 'Analysis',
    description: 'Advanced analytics and visualization specialist for business intelligence',
    capabilities: ['Statistical analysis', 'Data visualization', 'Trend identification', 'Predictive modeling'],
    tools: ['data_analysis', 'visualization', 'statistical_modeling', 'chart_generator', 'excel_processor'],
    status: 'Active',
    lastUpdated: '2024-01-13T12:00:00Z',
    isCustom: false
  },
  {
    id: '4',
    name: 'Team Coordinator',
    category: 'Orchestration',
    description: 'Manages and coordinates multiple agents to execute complex, multi-step workflows',
    capabilities: ['Workflow orchestration', 'Task delegation', 'Progress tracking', 'Resource optimization'],
    tools: ['agent_dispatcher', 'workflow_manager', 'progress_tracker'],
    status: 'Active',
    lastUpdated: '2024-01-12T12:00:00Z',
    isCustom: false
  },
  {
    id: '5',
    name: 'Marketing Content Creator',
    category: 'Content',
    description: 'Generates targeted marketing content, social media posts, and campaign materials',
    capabilities: ['Brand voice adaptation', 'Multi-platform content', 'SEO optimization', 'A/B test variants'],
    tools: ['content_generator', 'seo_analyzer', 'social_formatter', 'brand_guide'],
    status: 'Active',
    lastUpdated: '2024-01-11T12:00:00Z',
    isCustom: false
  },
  {
    id: '6',
    name: 'My Custom Agent',
    category: 'Custom',
    description: 'User-created agent for specialized internal processes and custom workflows',
    capabilities: ['Custom logic implementation', 'Internal system integration', 'Personalized workflows'],
    tools: ['custom_api', 'internal_db', 'workflow_builder'],
    status: 'Active',
    lastUpdated: '2024-01-10T12:00:00Z',
    isCustom: true
  }
];

interface UseAgentPersonasResult {
  personas: AgentPersona[];
  isLoading: boolean;
  error: string | null;
  createPersona: (request: CreateAgentRequest) => Promise<CreateAgentResponse>;
  updatePersona: (id: string, updates: Partial<AgentPersona>) => Promise<void>;
  deletePersona: (id: string) => Promise<void>;
  refetch: () => Promise<void>;
}

export const useAgentPersonas = (filters?: AgentPersonaFilters): UseAgentPersonasResult => {
  const [personas, setPersonas] = useState<AgentPersona[]>([]);
  const [isLoading, setIsLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  const fetchPersonas = useCallback(async () => {
    setIsLoading(true);
    setError(null);

    try {
      // TODO: Replace with actual API call when backend is ready
      // const response = await fetch(API_ENDPOINTS.GET_PERSONAS + buildQueryString(filters));
      // const data = await response.json();
      // setPersonas(data.personas);

      // For now, use mock data with client-side filtering
      await new Promise(resolve => setTimeout(resolve, 500)); // Simulate network delay

      let filteredPersonas = mockPersonas;

      if (filters) {
        if (filters.category && filters.category !== 'all') {
          switch (filters.category) {
            case 'research':
              filteredPersonas = filteredPersonas.filter(p =>
                p.category === 'Research' || p.category === 'Analysis'
              );
              break;
            case 'content':
              filteredPersonas = filteredPersonas.filter(p => p.category === 'Content');
              break;
            case 'orchestration':
              filteredPersonas = filteredPersonas.filter(p => p.category === 'Orchestration');
              break;
            case 'custom':
              filteredPersonas = filteredPersonas.filter(p => p.category === 'Custom');
              break;
          }
        }

        if (filters.status) {
          filteredPersonas = filteredPersonas.filter(p => p.status === filters.status);
        }

        if (filters.search) {
          const searchLower = filters.search.toLowerCase();
          filteredPersonas = filteredPersonas.filter(p =>
            p.name.toLowerCase().includes(searchLower) ||
            p.description.toLowerCase().includes(searchLower) ||
            p.capabilities.some(cap => cap.toLowerCase().includes(searchLower))
          );
        }

        if (filters.isCustom !== undefined) {
          filteredPersonas = filteredPersonas.filter(p => p.isCustom === filters.isCustom);
        }
      }

      setPersonas(filteredPersonas);
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Failed to fetch personas');
    } finally {
      setIsLoading(false);
    }
  }, [filters]);

  const createPersona = useCallback(async (request: CreateAgentRequest): Promise<CreateAgentResponse> => {
    setError(null);

    try {
      // TODO: Replace with actual API call
      // const response = await fetch(API_ENDPOINTS.CREATE_PERSONA, {
      //   method: 'POST',
      //   headers: { 'Content-Type': 'application/json' },
      //   body: JSON.stringify(request)
      // });
      // const result = await response.json();

      // Simulate API response
      await new Promise(resolve => setTimeout(resolve, 2000));

      const newPersona: CreateAgentResponse = {
        id: Date.now().toString(),
        name: request.name,
        category: request.category as any,
        description: `Generated agent for: ${request.purpose}`,
        capabilities: ['Generated capability 1', 'Generated capability 2', 'Generated capability 3'],
        tools: ['generated_tool_1', 'generated_tool_2'],
        status: 'Active',
        createdAt: new Date().toISOString()
      };

      // Add to local state for demo purposes
      const fullPersona: AgentPersona = {
        ...newPersona,
        lastUpdated: newPersona.createdAt,
        isCustom: true
      };

      setPersonas(prev => [...prev, fullPersona]);

      return newPersona;
    } catch (err) {
      const errorMessage = err instanceof Error ? err.message : 'Failed to create persona';
      setError(errorMessage);
      throw new Error(errorMessage);
    }
  }, []);

  const updatePersona = useCallback(async (id: string, updates: Partial<AgentPersona>): Promise<void> => {
    setError(null);

    try {
      // TODO: Replace with actual API call
      // await fetch(API_ENDPOINTS.UPDATE_PERSONA(id), {
      //   method: 'PATCH',
      //   headers: { 'Content-Type': 'application/json' },
      //   body: JSON.stringify(updates)
      // });

      // Update local state for demo purposes
      setPersonas(prev => prev.map(p =>
        p.id === id
          ? { ...p, ...updates, lastUpdated: new Date().toISOString() }
          : p
      ));
    } catch (err) {
      const errorMessage = err instanceof Error ? err.message : 'Failed to update persona';
      setError(errorMessage);
      throw new Error(errorMessage);
    }
  }, []);

  const deletePersona = useCallback(async (id: string): Promise<void> => {
    setError(null);

    try {
      // TODO: Replace with actual API call
      // await fetch(API_ENDPOINTS.DELETE_PERSONA(id), { method: 'DELETE' });

      // Update local state for demo purposes
      setPersonas(prev => prev.filter(p => p.id !== id));
    } catch (err) {
      const errorMessage = err instanceof Error ? err.message : 'Failed to delete persona';
      setError(errorMessage);
      throw new Error(errorMessage);
    }
  }, []);

  const refetch = useCallback(async () => {
    await fetchPersonas();
  }, [fetchPersonas]);

  useEffect(() => {
    fetchPersonas();
  }, [fetchPersonas]);

  return {
    personas,
    isLoading,
    error,
    createPersona,
    updatePersona,
    deletePersona,
    refetch
  };
};