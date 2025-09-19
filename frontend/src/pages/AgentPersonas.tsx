/**
 * AgentPersonas Page - User-Centric Agent Library Re-Architecture
 *
 * Implements the new 2-panel design following "Browse, Discover, and Create with Intent" philosophy:
 * - Panel 1: CategoryNavigator (fixed-width sidebar)
 * - Panel 2: Agent Library Grid with AgentCard components
 */

import { useState } from 'react';
import { CategoryNavigator } from '../components/personas/CategoryNavigator';
import { AgentCard } from '../components/personas/AgentCard';
import { CreateAgentModal } from '../components/personas/CreateAgentModal';
import { Button } from '../components/ui/Button';
import { Plus } from 'lucide-react';

interface AgentPersona {
  id: string;
  name: string;
  category: string;
  description: string;
  capabilities: string[];
  tools: string[];
  status: string;
  lastUpdated: string;
}

interface CreateAgentData {
  name: string;
  category: string;
  purpose: string;
}

export const AgentPersonasPage = () => {
  // Enhanced mock data with proper category mapping
  const personas: AgentPersona[] = [
    {
      id: '1',
      name: 'Web Researcher',
      category: 'Research',
      description: 'Specialized agent for comprehensive web research and competitive intelligence gathering',
      capabilities: ['Real-time web scraping', 'Competitive analysis', 'Market research', 'Source verification', 'Data synthesis'],
      tools: ['web_search', 'data_analysis', 'content_extraction', 'url_scraper'],
      status: 'Active',
      lastUpdated: '2024-01-15T12:00:00Z'
    },
    {
      id: '2',
      name: 'Executive Summarizer',
      category: 'Content',
      description: 'Creates concise, executive-level summaries and strategic briefs from complex documents',
      capabilities: ['Document synthesis', 'Key insight extraction', 'Executive formatting', 'Multi-source analysis'],
      tools: ['write_text', 'summarization', 'report_generation', 'document_parser'],
      status: 'Active',
      lastUpdated: '2024-01-14T12:00:00Z'
    },
    {
      id: '3',
      name: 'Data Analyst',
      category: 'Analysis',
      description: 'Advanced analytics and visualization specialist for business intelligence',
      capabilities: ['Statistical analysis', 'Data visualization', 'Trend identification', 'Predictive modeling'],
      tools: ['data_analysis', 'visualization', 'statistical_modeling', 'chart_generator', 'excel_processor'],
      status: 'Active',
      lastUpdated: '2024-01-13T12:00:00Z'
    },
    {
      id: '4',
      name: 'Team Coordinator',
      category: 'Orchestration',
      description: 'Manages and coordinates multiple agents to execute complex, multi-step workflows',
      capabilities: ['Workflow orchestration', 'Task delegation', 'Progress tracking', 'Resource optimization'],
      tools: ['agent_dispatcher', 'workflow_manager', 'progress_tracker'],
      status: 'Active',
      lastUpdated: '2024-01-12T12:00:00Z'
    },
    {
      id: '5',
      name: 'Marketing Content Creator',
      category: 'Content',
      description: 'Generates targeted marketing content, social media posts, and campaign materials',
      capabilities: ['Brand voice adaptation', 'Multi-platform content', 'SEO optimization', 'A/B test variants'],
      tools: ['content_generator', 'seo_analyzer', 'social_formatter', 'brand_guide'],
      status: 'Active',
      lastUpdated: '2024-01-11T12:00:00Z'
    },
    {
      id: '6',
      name: 'My Custom Agent',
      category: 'Custom',
      description: 'User-created agent for specialized internal processes and custom workflows',
      capabilities: ['Custom logic implementation', 'Internal system integration', 'Personalized workflows'],
      tools: ['custom_api', 'internal_db', 'workflow_builder'],
      status: 'Active',
      lastUpdated: '2024-01-10T12:00:00Z'
    }
  ];

  const [selectedCategory, setSelectedCategory] = useState('all');
  const [isCreateModalOpen, setIsCreateModalOpen] = useState(false);

  // Map category IDs to filter logic
  const getCategoryFilteredPersonas = (categoryId: string) => {
    switch (categoryId) {
      case 'all':
        return personas;
      case 'research':
        return personas.filter(p => p.category === 'Research' || p.category === 'Analysis');
      case 'content':
        return personas.filter(p => p.category === 'Content');
      case 'orchestration':
        return personas.filter(p => p.category === 'Orchestration');
      case 'custom':
        return personas.filter(p => p.category === 'Custom');
      default:
        return personas;
    }
  };

  const filteredPersonas = getCategoryFilteredPersonas(selectedCategory);

  // Get category display name
  const getCategoryDisplayName = (categoryId: string) => {
    switch (categoryId) {
      case 'all':
        return 'All Personas';
      case 'research':
        return 'Research & Analysis';
      case 'content':
        return 'Content & Documentation';
      case 'orchestration':
        return 'Team Orchestration';
      case 'custom':
        return 'Custom Agents';
      default:
        return 'All Personas';
    }
  };

  const handleCreateAgent = async (agentData: CreateAgentData) => {
    // TODO: Integrate with backend API
    console.log('Creating agent:', agentData);

    // For now, just simulate the creation
    await new Promise(resolve => setTimeout(resolve, 2000));

    // In a real implementation, this would call:
    // const response = await fetch('/api/v1/agent-personas/generate', {
    //   method: 'POST',
    //   headers: { 'Content-Type': 'application/json' },
    //   body: JSON.stringify(agentData)
    // });
  };

  const handleEditAgent = (agentId: string) => {
    // TODO: Navigate to edit page or open edit modal
    console.log('Edit agent:', agentId);
  };

  const handleAddToTeam = (agentId: string) => {
    // TODO: Add agent to current team composition
    console.log('Add to team:', agentId);
  };

  return (
    <div className="flex h-screen bg-navy-deep text-text-primary">
      {/* Panel 1: Category Navigator (Fixed-width left sidebar) */}
      <div className="w-64 border-r border-gray-700 flex-shrink-0">
        <CategoryNavigator
          selectedCategory={selectedCategory}
          onSelectCategory={setSelectedCategory}
        />
      </div>

      {/* Panel 2: Agent Library Grid (Remaining width main content) */}
      <div className="flex-1 flex flex-col overflow-hidden">
        {/* Enhanced Header */}
        <div className="flex items-center justify-between p-6 border-b border-grey-600/30 bg-gradient-to-r from-navy-deep via-navy-medium/50 to-navy-deep backdrop-blur-sm">
          <div className="flex items-center gap-4">
            <div className="flex flex-col">
              <h1 className="text-2xl font-bold text-text-primary tracking-tight mb-1">
                {getCategoryDisplayName(selectedCategory)}
              </h1>
              <div className="flex items-center gap-2">
                <div className="flex items-center">
                  <div className="w-2 h-2 rounded-full bg-success mr-2 animate-pulse shadow-sm"></div>
                  <p className="text-text-secondary font-medium tracking-wide">
                    {filteredPersonas.length} agent{filteredPersonas.length !== 1 ? 's' : ''} available
                  </p>
                </div>
                {selectedCategory !== 'all' && (
                  <div className="text-text-tertiary text-sm font-medium">
                    • Filtered by category
                  </div>
                )}
              </div>
            </div>
          </div>
          <Button
            onClick={() => setIsCreateModalOpen(true)}
            className="flex items-center gap-2"
            size="md"
          >
            <Plus className="h-4 w-4 group-hover:rotate-90 transition-transform duration-300" />
            Create New Agent
          </Button>
        </div>

        {/* Enhanced Agent Grid */}
        <div className="flex-1 overflow-y-auto p-6 bg-gradient-to-br from-navy-deep/50 to-navy-light/20">
          {filteredPersonas.length > 0 ? (
            <div className="grid grid-cols-1 md:grid-cols-2 xl:grid-cols-3 gap-6 max-w-7xl mx-auto">
              {filteredPersonas.map((persona, index) => (
                <div
                  key={persona.id}
                  className="animate-fade-in-up"
                  style={{
                    animationDelay: `${index * 100}ms`
                  }}
                >
                  <AgentCard
                    persona={persona}
                    onEdit={handleEditAgent}
                    onAddToTeam={handleAddToTeam}
                  />
                </div>
              ))}
            </div>
          ) : (
            <div className="flex flex-col items-center justify-center h-64 text-center max-w-md mx-auto">
              <div className="mb-6 p-4 rounded-full bg-gradient-to-br from-grey-700/50 to-grey-600/30 border border-grey-600/40 shadow-lg">
                <Plus className="h-12 w-12 text-text-tertiary" />
              </div>
              <h3 className="text-text-primary text-xl font-semibold mb-2 tracking-tight">
                No agents in this category
              </h3>
              <p className="text-text-secondary text-sm mb-6 leading-relaxed font-medium">
                Create your first agent persona to get started with AI-powered workflows
              </p>
              <Button
                onClick={() => setIsCreateModalOpen(true)}
                size="md"
              >
                <Plus className="h-4 w-4 mr-2 group-hover:rotate-90 transition-transform duration-300" />
                Create Your First Agent
              </Button>
            </div>
          )}
        </div>
      </div>

      {/* Create Agent Modal */}
      <CreateAgentModal
        isOpen={isCreateModalOpen}
        onClose={() => setIsCreateModalOpen(false)}
        onCreateAgent={handleCreateAgent}
      />
    </div>
  );
};