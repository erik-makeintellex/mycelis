/**
 * AgentPersonas Page - User-Centric Agent Library Re-Architecture
 *
 * Implements the modern tab-based design following "Browse, Discover, and Create with Intent" philosophy:
 * - Header: CategoryNavigator (horizontal tab navigation)
 * - Main: Agent Library Grid with AgentCard components
 */

import { useState } from 'react';
import { TeamsSidebar } from '../components/personas/TeamsSidebar';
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

  const [selectedTeams, setSelectedTeams] = useState(['all']);
  const [isCreateModalOpen, setIsCreateModalOpen] = useState(false);

  // Map team IDs to filter logic for multiple teams
  const getMultiTeamFilteredPersonas = (teamIds: string[]) => {
    if (teamIds.includes('all')) {
      return personas;
    }

    const allFilteredPersonas = new Set<AgentPersona>();

    teamIds.forEach(teamId => {
      let teamPersonas: AgentPersona[] = [];

      switch (teamId) {
        case 'research-team':
          teamPersonas = personas.filter(p => p.category === 'Research' || p.category === 'Analysis');
          break;
        case 'content-team':
          teamPersonas = personas.filter(p => p.category === 'Content');
          break;
        case 'analysis-team':
          teamPersonas = personas.filter(p => p.category === 'Analysis');
          break;
        case 'orchestration-team':
          teamPersonas = personas.filter(p => p.category === 'Orchestration');
          break;
        case 'custom-team':
          teamPersonas = personas.filter(p => p.category === 'Custom');
          break;
      }

      teamPersonas.forEach(persona => allFilteredPersonas.add(persona));
    });

    return Array.from(allFilteredPersonas);
  };

  const filteredPersonas = getMultiTeamFilteredPersonas(selectedTeams);
  console.log('Selected teams:', selectedTeams, 'Filtered personas:', filteredPersonas.length);

  // Get display name for multiple teams
  const getSelectedTeamsDisplayName = (teamIds: string[]) => {
    if (teamIds.includes('all') || teamIds.length === 0) {
      return 'All Agents';
    }

    if (teamIds.length === 1) {
      const teamId = teamIds[0];
      switch (teamId) {
        case 'research-team': return 'Research Team';
        case 'content-team': return 'Content Team';
        case 'analysis-team': return 'Analysis Team';
        case 'orchestration-team': return 'Orchestration Team';
        case 'custom-team': return 'Custom Team';
        default: return 'Selected Team';
      }
    }

    return `${teamIds.length} Teams Selected`;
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

  const handleToggleTeam = (teamId: string) => {
    setSelectedTeams(prev => {
      console.log('Toggling team:', teamId, 'Current selection:', prev);

      if (teamId === 'all') {
        return ['all'];
      }

      // Remove 'all' when selecting specific teams
      const filteredTeams = prev.filter(id => id !== 'all');

      if (filteredTeams.includes(teamId)) {
        // Remove team
        const newTeams = filteredTeams.filter(id => id !== teamId);
        const result = newTeams.length === 0 ? ['all'] : newTeams;
        console.log('Removing team, new selection:', result);
        return result;
      } else {
        // Add team
        const result = [...filteredTeams, teamId];
        console.log('Adding team, new selection:', result);
        return result;
      }
    });
  };

  return (
    <div className="flex flex-row h-screen bg-navy-deep text-text-primary -mx-4 -my-8 sm:-mx-6 lg:-mx-8" style={{ display: 'flex', flexDirection: 'row', height: '100vh' }}>
      {/* Left Sidebar: Teams */}
      <TeamsSidebar
        selectedTeams={selectedTeams}
        onToggleTeam={handleToggleTeam}
      />

      {/* Main Content: Agent Library */}
      <div className="flex-1 flex flex-col overflow-hidden">
        {/* Enhanced Content Header with Professional Typography */}
        <div className="flex items-center justify-between p-6 md:p-8 border-b border-grey-600/30 bg-gradient-to-r from-navy-deep via-navy-medium/50 to-navy-deep backdrop-blur-sm">
          <div className="flex items-center gap-6">
            <div className="flex flex-col space-y-3">
              <h1 className="text-3xl font-bold text-text-primary tracking-tight leading-tight">
                {getSelectedTeamsDisplayName(selectedTeams)}
              </h1>
              <div className="flex items-center gap-4">
                <div className="flex items-center">
                  <div className="w-2.5 h-2.5 rounded-full bg-success mr-3 animate-pulse shadow-sm"></div>
                  <p className="text-text-secondary font-medium text-base tracking-wide">
                    {filteredPersonas.length} agent{filteredPersonas.length !== 1 ? 's' : ''} available
                  </p>
                </div>
                {!selectedTeams.includes('all') && selectedTeams.length > 0 && (
                  <div className="text-text-tertiary text-sm font-medium bg-navy-medium/60 px-3 py-1 rounded-full border border-grey-600/40">
                    • {selectedTeams.length} team{selectedTeams.length !== 1 ? 's' : ''} selected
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

        {/* Enhanced Agent Grid with Improved Spacing */}
        <div className="flex-1 overflow-y-auto p-6 md:p-8 bg-gradient-to-br from-navy-deep/50 to-navy-light/20">
          {filteredPersonas.length > 0 ? (
            <div className="grid grid-cols-1 lg:grid-cols-2 xl:grid-cols-3 2xl:grid-cols-4 gap-6 md:gap-8">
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
            <div className="flex flex-col items-center justify-center h-80 text-center max-w-lg mx-auto px-6">
              <div className="mb-8 p-6 rounded-full bg-gradient-to-br from-grey-700/50 to-grey-600/30 border border-grey-600/40 shadow-lg">
                <Plus className="h-16 w-16 text-text-tertiary" />
              </div>
              <h3 className="text-text-primary text-2xl font-semibold mb-4 tracking-tight leading-tight">
                No agents in this team
              </h3>
              <p className="text-text-secondary text-base mb-8 leading-relaxed font-medium max-w-md">
                Create your first agent persona to get started with AI-powered workflows and unlock powerful automation capabilities.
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