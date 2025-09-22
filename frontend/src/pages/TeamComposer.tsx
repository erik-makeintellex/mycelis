/**
 * Team Composer - Zero-Tolerance Three-Panel Layout
 *
 * Exact implementation of the visual blueprint:
 * - Panel 1: Teams (w-72, navy-deep)
 * - Panel 2: Agent Library (w-96, navy-deep)
 * - Panel 3: Selected Team (flex-grow)
 */

import React, { useState, useEffect } from 'react';
import {
  PlusIcon,
  MagnifyingGlassIcon,
  UserGroupIcon,
} from '@heroicons/react/24/outline';
import { Cpu } from 'lucide-react';
import { agentPersonasApi, type AgentPersona } from '../services/agentPersonas';
import { CompactAgentCard, AgentCardProvider } from '../components/ui/CompactAgentCard';
import { type AgentCardData } from '../components/team-composer/AgentCard';

// Mock data for demonstration
const mockTeams = [
  { id: 'research-team', name: 'Research Team' },
  { id: 'content-team', name: 'Content Team' },
  { id: 'analysis-team', name: 'Analysis Team' },
];

const mockPersonas: AgentPersona[] = [
  {
    persona_id: "web-researcher-001",
    name: "Web Researcher",
    description: "Specialized agent for web research and information gathering",
    category: "research",
    system_prompt: "",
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
    description: "Creates executive briefs and summaries",
    category: "analysis",
    system_prompt: "",
    allowed_tools: ["write_text_file"],
    default_provider: "ollama",
    default_model: "llama3.1:8b",
    is_active: true,
    created_at: new Date().toISOString(),
    updated_at: new Date().toISOString()
  },
  {
    persona_id: "data-analyst-001",
    name: "Data Analyst",
    description: "Analyzes data patterns and generates insights",
    category: "analysis",
    system_prompt: "",
    allowed_tools: ["database_query"],
    default_provider: "ollama",
    default_model: "llama3.1:8b",
    is_active: true,
    created_at: new Date().toISOString(),
    updated_at: new Date().toISOString()
  },
  {
    persona_id: "content-writer-001",
    name: "Content Writer",
    description: "Creates engaging content and marketing materials",
    category: "content",
    system_prompt: "",
    allowed_tools: ["write_text_file"],
    default_provider: "ollama",
    default_model: "llama3.1:8b",
    is_active: true,
    created_at: new Date().toISOString(),
    updated_at: new Date().toISOString()
  }
];

const TeamComposerContent: React.FC = () => {
  // Panel 1 state
  const [selectedTeamId, setSelectedTeamId] = useState('research-team');

  // Panel 2 state
  const [availableAgents, setAvailableAgents] = useState<AgentCardData[]>([]);
  const [filteredAgents, setFilteredAgents] = useState<AgentCardData[]>([]);
  const [searchQuery, setSearchQuery] = useState('');

  // Panel 3 state
  const [teamMembers, setTeamMembers] = useState<AgentCardData[]>([]);

  useEffect(() => {
    loadAvailableAgents();
  }, []);

  useEffect(() => {
    // Filter agents based on search
    let filtered = availableAgents;
    if (searchQuery.trim()) {
      const query = searchQuery.toLowerCase();
      filtered = filtered.filter(agent =>
        agent.name.toLowerCase().includes(query) ||
        agent.description.toLowerCase().includes(query)
      );
    }

    // Remove agents already in team
    const teamMemberIds = teamMembers.map(member => member.persona_id);
    filtered = filtered.filter(agent => !teamMemberIds.includes(agent.persona_id));

    setFilteredAgents(filtered);
  }, [availableAgents, searchQuery, teamMembers]);

  const loadAvailableAgents = async () => {
    try {
      const response = await agentPersonasApi.listPersonas();
      const agents = response.personas.map(convertToAgentCardData);
      setAvailableAgents(agents);
    } catch (error) {
      console.warn('API unavailable, using mock data:', error);
      const agents = mockPersonas.map(convertToAgentCardData);
      setAvailableAgents(agents);
    }
  };

  const convertToAgentCardData = (persona: AgentPersona): AgentCardData => ({
    persona_id: persona.persona_id,
    name: persona.name,
    description: persona.description || '',
    category: persona.category || 'Custom',
    allowed_tools: persona.allowed_tools,
    is_active: persona.is_active,
  });

  const handleAddToTeam = (agent: AgentCardData) => {
    if (!teamMembers.find(member => member.persona_id === agent.persona_id)) {
      setTeamMembers(prev => [...prev, agent]);
    }
  };

  const handleRemoveFromTeam = (personaId: string) => {
    setTeamMembers(prev => prev.filter(member => member.persona_id !== personaId));
  };

  const handleConfigure = (personaId: string) => {
    console.log('Configure agent:', personaId);
  };

  const handleCreateTeam = () => {
    console.log('Create new team');
  };

  const handleDeployTeam = () => {
    console.log('Deploy team:', { teamId: selectedTeamId, members: teamMembers });
  };

  const selectedTeam = mockTeams.find(team => team.id === selectedTeamId);

  return (
    <div className="flex h-screen">
      {/* Panel 1: Teams (w-64, navy-deep) */}
      <div className="w-64 bg-navy-deep h-full flex flex-col">
        {/* Header */}
        <div className="p-4 border-b border-gray-700">
          <div className="flex items-center justify-between mb-4">
            <h2 className="text-xl font-bold text-white">Teams</h2>
            <button
              onClick={handleCreateTeam}
              className="bg-blue-electric hover:bg-blue-electric/80 text-white px-3 py-1.5 rounded text-sm font-medium flex items-center space-x-1"
            >
              <PlusIcon className="w-4 h-4" />
              <span>Create Team</span>
            </button>
          </div>
        </div>

        {/* Teams List */}
        <div className="flex-1 p-4">
          {mockTeams.map((team) => (
            <button
              key={team.id}
              onClick={() => setSelectedTeamId(team.id)}
              className={`w-full text-left p-2 rounded mb-2 transition-colors ${
                selectedTeamId === team.id
                  ? 'bg-navy-medium text-white'
                  : 'text-gray-300 hover:bg-navy-medium/50'
              }`}
            >
              {team.name}
            </button>
          ))}
        </div>
      </div>

      {/* Panel 2: Agent Library (w-80, navy-deep, border-r) */}
      <div className="w-80 bg-navy-deep h-full flex flex-col border-r border-gray-700">
        {/* Header */}
        <div className="p-4 border-b border-gray-700">
          <h2 className="text-xl font-bold text-white mb-4">Agent Library</h2>

          {/* Search Input */}
          <div className="relative">
            <MagnifyingGlassIcon className="absolute left-3 top-1/2 transform -translate-y-1/2 w-4 h-4 text-gray-400" />
            <input
              type="text"
              placeholder="Search agents..."
              value={searchQuery}
              onChange={(e) => setSearchQuery(e.target.value)}
              className="w-full bg-navy-medium border border-gray-600 rounded-lg pl-10 pr-4 py-2 text-white placeholder-gray-400 focus:border-blue-electric focus:outline-none"
            />
          </div>
        </div>

        {/* Agents List - Grid Layout for Compact Cards */}
        <div className="flex-1 p-4 overflow-y-auto">
          {filteredAgents.length === 0 ? (
            <div className="text-center py-8">
              <Cpu className="w-8 h-8 text-gray-400 mx-auto mb-2" />
              <p className="text-gray-400 text-sm">
                {searchQuery ? 'No matching agents found' : 'All agents are in your team'}
              </p>
            </div>
          ) : (
            <div className="grid grid-cols-1 gap-2">
              {filteredAgents.map((agent) => (
                <CompactAgentCard
                  key={agent.persona_id}
                  persona={{
                    id: agent.persona_id,
                    name: agent.name,
                    category: agent.category,
                    description: agent.description,
                    capabilities: agent.allowed_tools.map(tool => `Skilled with ${tool}`),
                    tools: agent.allowed_tools,
                    status: agent.is_active ? 'Active' : 'Inactive',
                    lastUpdated: new Date().toISOString(),
                    provider: 'Local System',
                    backend_connection_id: 'default-ollama'
                  }}
                  variant="library"
                  onAddToTeam={() => handleAddToTeam(agent)}
                />
              ))}
            </div>
          )}
        </div>
      </div>

      {/* Panel 3: Selected Team (flex-grow) */}
      <div className="flex-1 bg-gray-50 h-full flex flex-col">
        {/* Header */}
        <div className="p-6 border-b border-gray-200 bg-white">
          <div className="flex items-center justify-between">
            <h1 className="text-2xl font-bold text-gray-900">
              Selected Team: {selectedTeam?.name}
            </h1>
            <button
              onClick={handleDeployTeam}
              disabled={teamMembers.length === 0}
              className="bg-blue-electric hover:bg-blue-electric/80 disabled:bg-gray-300 disabled:cursor-not-allowed text-white px-6 py-2 rounded-lg font-medium"
            >
              Deploy Team
            </button>
          </div>
        </div>

        {/* Team Members Section */}
        <div className="flex-1 p-6">
          <h2 className="text-lg font-semibold text-gray-900 mb-4">Team Members</h2>

          {teamMembers.length === 0 ? (
            <div className="text-center py-12">
              <UserGroupIcon className="w-12 h-12 text-gray-400 mx-auto mb-4" />
              <p className="text-gray-500 text-lg mb-2">No team members selected</p>
              <p className="text-gray-400">Add agents from the Agent Library to build your team</p>
            </div>
          ) : (
            <div className="grid grid-cols-1 xl:grid-cols-2 gap-2 overflow-y-auto">
              {teamMembers.map((member) => (
                <CompactAgentCard
                  key={member.persona_id}
                  persona={{
                    id: member.persona_id,
                    name: member.name,
                    category: member.category,
                    description: member.description,
                    capabilities: member.allowed_tools.map(tool => `Skilled with ${tool}`),
                    tools: member.allowed_tools,
                    status: member.is_active ? 'Active' : 'Inactive',
                    lastUpdated: new Date().toISOString(),
                    provider: 'Local System',
                    backend_connection_id: 'default-ollama'
                  }}
                  variant="team"
                  onRemoveFromTeam={handleRemoveFromTeam}
                  onEdit={handleConfigure}
                />
              ))}
            </div>
          )}
        </div>
      </div>
    </div>
  );
};

export const TeamComposer: React.FC = () => {
  return (
    <AgentCardProvider>
      <TeamComposerContent />
    </AgentCardProvider>
  );
};