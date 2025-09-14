/**
 * Professional Executive Brief page for team deployment and workflow management.
 *
 * Provides the primary interface for deploying AI agent teams and monitoring
 * workflow execution. Implements a comprehensive 4-tab interface for team
 * deployment, active team monitoring, task tracking, and results viewing,
 * supporting the complete agent orchestration lifecycle.
 *
 * Key Features:
 * - Team deployment interface with persona selection and configuration
 * - Active teams monitoring with real-time status updates
 * - Running tasks dashboard with progress tracking and detailed views
 * - Results visualization with MCP context viewer integration
 * - Live navigation to MCP Context Viewer for real-time workflow monitoring
 * - Professional layout with MakeIntellex design system compliance
 *
 * The page serves as the primary entry point for executive-level workflow
 * management, providing comprehensive oversight of agent operations and
 * supporting the Four Pillars architecture through integrated orchestration.
 *
 * @returns {JSX.Element} Professional executive brief interface with 4-tab layout
 */

import React, { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { 
  UserGroupIcon, 
  PlayIcon, 
  DocumentTextIcon,
  EyeIcon,
  RocketLaunchIcon
} from '@heroicons/react/24/outline';
import { useDeployTeam, useTeamsList, useTasksList } from '../hooks/useApi';
import { TeamDeploymentForm } from '../components/TeamDeploymentForm';

type TabType = 'deploy' | 'active-teams' | 'running-tasks' | 'results';

export const ProfessionalExecutiveBrief: React.FC = () => {
  const [activeTab, setActiveTab] = useState<TabType>('deploy');
  const [deploymentError, setDeploymentError] = useState<string | null>(null);
  const navigate = useNavigate();

  const { data: teamsData, isLoading: teamsLoading, refetch: refetchTeams } = useTeamsList({
    team_type_filter: 'executive_briefing'
  });
  
  const { data: tasksData, isLoading: tasksLoading, refetch: refetchTasks } = useTasksList({
    task_type_filter: 'executive_brief'
  });

  const deployTeam = useDeployTeam();

  const handleDeployTeam = async (data: any) => {
    setDeploymentError(null); // Clear any previous errors
    
    try {
      const response = await deployTeam.mutateAsync({
        task_title: data.task_title || `${data.name} - Executive Brief`,
        task_description: data.description || 'Generate comprehensive executive briefing',
        task_type: 'executive_brief',
        team_name: data.name,
        team_type: 'executive_briefing',
        ai_provider: data.ai_provider,
        model_name: data.model_name,
        parameters: data.configuration || {},
      });
      
      // Navigate to MCP Context Viewer with the task ID
      if (response.task_id) {
        console.log('[Deploy Team] Success! Navigating to MCP Context Viewer with task ID:', response.task_id);
        navigate(`/mcp-context?taskId=${response.task_id}`);
      } else {
        console.warn('[Deploy Team] No task_id in response, falling back to teams tab');
        // Fallback if no task_id in response
        setActiveTab('active-teams');
        refetchTeams();
      }
    } catch (error) {
      console.error('Failed to deploy team:', error);
      setDeploymentError(
        error instanceof Error 
          ? error.message 
          : 'Failed to deploy team. Please check your configuration and try again.'
      );
    }
  };

  const tabs = [
    { id: 'deploy', name: 'Deploy', icon: RocketLaunchIcon },
    { id: 'active-teams', name: 'Active Teams', icon: UserGroupIcon },
    { id: 'running-tasks', name: 'Running Tasks', icon: PlayIcon },
    { id: 'results', name: 'Results', icon: EyeIcon },
  ];

  const runningTasks = tasksData?.tasks.filter(task => task.status === 'running') || [];
  const completedTasks = tasksData?.tasks.filter(task => task.status === 'completed') || [];

  return (
    <div>
      {/* Header Section */}
      <div style={{ marginBottom: '2rem' }}>
        <h1 style={{ 
          fontSize: '3rem', 
          fontWeight: 'bold', 
          color: 'white', 
          marginBottom: '0.5rem' 
        }}>Executive Brief</h1>
        <p style={{ color: '#8FA8CC', fontSize: '1.375rem' }}>Deploy and manage AI teams for executive briefings and analysis.</p>
      </div>

      {/* Tab Navigation */}
      <div style={{ marginBottom: '2rem' }}>
        <nav style={{ 
          display: 'flex', 
          gap: '0.25rem', 
          padding: '0.25rem', 
          borderRadius: '0.5rem', 
          backgroundColor: '#0D1A2E' 
        }}>
          {tabs.map((tab) => {
            const Icon = tab.icon;
            const isActive = activeTab === tab.id;
            
            return (
              <button
                key={tab.id}
                onClick={() => setActiveTab(tab.id as TabType)}
                style={{
                  display: 'flex',
                  alignItems: 'center',
                  gap: '0.5rem',
                  padding: '0.75rem 1.25rem',
                  borderRadius: '0.5rem',
                  fontSize: '1.125rem',
                  fontWeight: '500',
                  border: 'none',
                  cursor: 'pointer',
                  transition: 'all 0.2s',
                  backgroundColor: isActive ? '#1A3A69' : 'transparent',
                  color: isActive ? 'white' : '#9CA3AF'
                }}
                onMouseOver={(e) => {
                  if (!isActive) {
                    e.currentTarget.style.backgroundColor = 'rgba(75, 85, 99, 0.5)';
                    e.currentTarget.style.color = 'white';
                  }
                }}
                onMouseOut={(e) => {
                  if (!isActive) {
                    e.currentTarget.style.backgroundColor = 'transparent';
                    e.currentTarget.style.color = '#9CA3AF';
                  }
                }}
              >
                <Icon style={{ width: '0.875rem', height: '0.875rem' }} />
                <span>{tab.name}</span>
                {/* Tab badges */}
                {tab.id === 'active-teams' && teamsData?.total > 0 && (
                  <span style={{
                    backgroundColor: 'rgba(59, 130, 246, 0.2)',
                    color: '#60a5fa',
                    padding: '0.125rem 0.5rem',
                    borderRadius: '9999px',
                    fontSize: '0.875rem'
                  }}>
                    {teamsData.total}
                  </span>
                )}
                {tab.id === 'running-tasks' && runningTasks.length > 0 && (
                  <span style={{
                    backgroundColor: 'rgba(245, 158, 11, 0.2)',
                    color: '#fbbf24',
                    padding: '0.125rem 0.5rem',
                    borderRadius: '9999px',
                    fontSize: '0.875rem'
                  }}>
                    {runningTasks.length}
                  </span>
                )}
                {tab.id === 'results' && completedTasks.length > 0 && (
                  <span style={{
                    backgroundColor: 'rgba(34, 197, 94, 0.2)',
                    color: '#4ade80',
                    padding: '0.125rem 0.5rem',
                    borderRadius: '9999px',
                    fontSize: '0.875rem'
                  }}>
                    {completedTasks.length}
                  </span>
                )}
              </button>
            );
          })}
        </nav>
      </div>

      {/* Tab Content */}
      <div>
        {activeTab === 'deploy' && (
          <div 
            style={{ 
              backgroundColor: '#0D1A2E',
              borderRadius: '0.5rem',
              padding: '2rem',
              boxShadow: '0 10px 15px -3px rgba(0, 0, 0, 0.1), 0 4px 6px -2px rgba(0, 0, 0, 0.05)'
            }}
          >
            <h2 style={{ 
              fontSize: '1.75rem', 
              fontWeight: '600', 
              color: 'white', 
              marginBottom: '1.5rem' 
            }}>Deploy Executive Briefing Team</h2>
            
            {/* Error Display */}
            {deploymentError && (
              <div style={{
                backgroundColor: 'rgba(239, 68, 68, 0.1)',
                border: '1px solid rgba(239, 68, 68, 0.3)',
                borderRadius: '0.5rem',
                padding: '1rem',
                marginBottom: '1.5rem'
              }}>
                <div style={{
                  display: 'flex',
                  alignItems: 'center',
                  gap: '0.5rem'
                }}>
                  <div style={{
                    width: '1.25rem',
                    height: '1.25rem',
                    borderRadius: '50%',
                    backgroundColor: 'rgba(239, 68, 68, 0.2)',
                    display: 'flex',
                    alignItems: 'center',
                    justifyContent: 'center'
                  }}>
                    <span style={{ color: '#f87171', fontSize: '0.875rem' }}>!</span>
                  </div>
                  <div>
                    <h3 style={{ color: '#f87171', fontSize: '1rem', fontWeight: '600', margin: 0 }}>Deployment Failed</h3>
                    <p style={{ color: '#fca5a5', fontSize: '0.875rem', margin: '0.25rem 0 0' }}>{deploymentError}</p>
                  </div>
                </div>
              </div>
            )}
            
            <TeamDeploymentForm 
              onSubmit={handleDeployTeam}
              isLoading={deployTeam.isPending}
            />
          </div>
        )}

        {activeTab === 'active-teams' && (
          <div>
            {teamsLoading ? (
              <div style={{ 
                display: 'flex', 
                alignItems: 'center', 
                justifyContent: 'center', 
                padding: '3rem 0' 
              }}>
                <div style={{
                  width: '2rem',
                  height: '2rem',
                  borderRadius: '50%',
                  border: '2px solid transparent',
                  borderTop: '2px solid #00BFFF',
                  animation: 'spin 1s linear infinite'
                }}></div>
                <span style={{ marginLeft: '0.75rem', color: '#8FA8CC', fontSize: '1.125rem' }}>Loading teams...</span>
              </div>
            ) : teamsData?.teams.length === 0 ? (
              // Empty State
              <div 
                style={{ 
                  backgroundColor: '#0D1A2E',
                  borderRadius: '0.5rem',
                  padding: '3rem',
                  textAlign: 'center' as const,
                  boxShadow: '0 10px 15px -3px rgba(0, 0, 0, 0.1), 0 4px 6px -2px rgba(0, 0, 0, 0.05)'
                }}
              >
                <UserGroupIcon style={{ 
                  width: '3rem', 
                  height: '3rem', 
                  color: '#6b7280', 
                  margin: '0 auto 1rem' 
                }} />
                <h3 style={{ 
                  fontSize: '1.75rem', 
                  fontWeight: '600', 
                  color: 'white', 
                  marginBottom: '0.5rem' 
                }}>No active teams found.</h3>
                <p style={{ 
                  color: '#9CA3AF', 
                  fontSize: '1.125rem', 
                  marginBottom: '1.5rem' 
                }}>Deploy your first Executive Briefing Team to get started.</p>
                <button
                  onClick={() => setActiveTab('deploy')}
                  style={{
                    display: 'inline-flex',
                    alignItems: 'center',
                    padding: '0.75rem 1.5rem',
                    borderRadius: '0.5rem',
                    fontSize: '1.125rem',
                    fontWeight: '500',
                    border: 'none',
                    cursor: 'pointer',
                    backgroundColor: '#00BFFF',
                    color: '#0D1A2E',
                    textDecoration: 'none'
                  }}
                >
                  <RocketLaunchIcon style={{ width: '0.875rem', height: '0.875rem', marginRight: '0.5rem' }} />
                  Deploy a New Team
                </button>
              </div>
            ) : (
              // Data Table
              <div 
                style={{ 
                  backgroundColor: '#0D1A2E',
                  borderRadius: '0.5rem',
                  boxShadow: '0 10px 15px -3px rgba(0, 0, 0, 0.1), 0 4px 6px -2px rgba(0, 0, 0, 0.05)',
                  overflow: 'hidden'
                }}
              >
                <div style={{ overflowX: 'auto' }}>
                  <table style={{ width: '100%', borderCollapse: 'collapse' }}>
                    <thead style={{ backgroundColor: '#1A3A69' }}>
                      <tr>
                        <th style={{
                          padding: '1rem 1.5rem',
                          textAlign: 'left',
                          fontSize: '1.125rem',
                          fontWeight: '600',
                          color: '#8FA8CC',
                          textTransform: 'uppercase',
                          letterSpacing: '0.05em',
                          borderBottom: '1px solid #374151'
                        }}>
                          Team ID
                        </th>
                        <th style={{
                          padding: '1rem 1.5rem',
                          textAlign: 'left',
                          fontSize: '1.125rem',
                          fontWeight: '600',
                          color: '#8FA8CC',
                          textTransform: 'uppercase',
                          letterSpacing: '0.05em',
                          borderBottom: '1px solid #374151'
                        }}>
                          Name
                        </th>
                        <th style={{
                          padding: '1rem 1.5rem',
                          textAlign: 'left',
                          fontSize: '1.125rem',
                          fontWeight: '600',
                          color: '#8FA8CC',
                          textTransform: 'uppercase',
                          letterSpacing: '0.05em',
                          borderBottom: '1px solid #374151'
                        }}>
                          Status
                        </th>
                        <th style={{
                          padding: '1rem 1.5rem',
                          textAlign: 'left',
                          fontSize: '1.125rem',
                          fontWeight: '600',
                          color: '#8FA8CC',
                          textTransform: 'uppercase',
                          letterSpacing: '0.05em',
                          borderBottom: '1px solid #374151'
                        }}>
                          Agents
                        </th>
                        <th style={{
                          padding: '1rem 1.5rem',
                          textAlign: 'left',
                          fontSize: '1.125rem',
                          fontWeight: '600',
                          color: '#8FA8CC',
                          textTransform: 'uppercase',
                          letterSpacing: '0.05em',
                          borderBottom: '1px solid #374151'
                        }}>
                          Created At
                        </th>
                      </tr>
                    </thead>
                    <tbody>
                      {teamsData?.teams.map((team, index) => (
                        <tr key={team.team_id} style={{
                          backgroundColor: 'transparent',
                          borderBottom: index < teamsData.teams.length - 1 ? '1px solid #374151' : 'none'
                        }}
                        onMouseOver={(e) => e.currentTarget.style.backgroundColor = 'rgba(75, 85, 99, 0.3)'}
                        onMouseOut={(e) => e.currentTarget.style.backgroundColor = 'transparent'}>
                          <td style={{
                            padding: '1rem 1.5rem',
                            whiteSpace: 'nowrap',
                            fontSize: '1.125rem',
                            fontFamily: 'monospace',
                            color: '#9CA3AF'
                          }}>
                            {team.team_id.split('-')[0]}...
                          </td>
                          <td style={{
                            padding: '1rem 1.5rem',
                            whiteSpace: 'nowrap'
                          }}>
                            <div>
                              <div style={{ fontSize: '1.125rem', fontWeight: '500', color: 'white' }}>{team.name}</div>
                              <div style={{ fontSize: '1rem', color: '#9CA3AF' }}>{team.team_type}</div>
                            </div>
                          </td>
                          <td style={{
                            padding: '1rem 1.5rem',
                            whiteSpace: 'nowrap'
                          }}>
                            <span style={{
                              display: 'inline-flex',
                              padding: '0.25rem 0.75rem',
                              fontSize: '0.875rem',
                              fontWeight: '600',
                              borderRadius: '9999px',
                              backgroundColor: team.status === 'ready' ? 'rgba(34, 197, 94, 0.2)' :
                                               team.status === 'deploying' ? 'rgba(245, 158, 11, 0.2)' :
                                               'rgba(239, 68, 68, 0.2)',
                              color: team.status === 'ready' ? '#4ade80' :
                                     team.status === 'deploying' ? '#fbbf24' :
                                     '#f87171'
                            }}>
                              {team.status}
                            </span>
                          </td>
                          <td style={{
                            padding: '1rem 1.5rem',
                            whiteSpace: 'nowrap',
                            fontSize: '1.125rem',
                            color: '#D1D5DB'
                          }}>
                            {team.agents_count}
                          </td>
                          <td style={{
                            padding: '1rem 1.5rem',
                            whiteSpace: 'nowrap',
                            fontSize: '1.125rem',
                            color: '#9CA3AF'
                          }}>
                            {new Date(team.created_at * 1000).toLocaleDateString()}
                          </td>
                        </tr>
                      ))}
                    </tbody>
                  </table>
                </div>
              </div>
            )}
          </div>
        )}

        {activeTab === 'running-tasks' && (
          <div>
            {tasksLoading ? (
              <div style={{ 
                display: 'flex', 
                alignItems: 'center', 
                justifyContent: 'center', 
                padding: '3rem 0' 
              }}>
                <div style={{
                  width: '2rem',
                  height: '2rem',
                  borderRadius: '50%',
                  border: '2px solid transparent',
                  borderTop: '2px solid #00BFFF',
                  animation: 'spin 1s linear infinite'
                }}></div>
                <span style={{ marginLeft: '0.75rem', color: '#8FA8CC', fontSize: '1.125rem' }}>Loading tasks...</span>
              </div>
            ) : runningTasks.length === 0 ? (
              // Empty State
              <div 
                style={{ 
                  backgroundColor: '#0D1A2E',
                  borderRadius: '0.5rem',
                  padding: '3rem',
                  textAlign: 'center' as const,
                  boxShadow: '0 10px 15px -3px rgba(0, 0, 0, 0.1), 0 4px 6px -2px rgba(0, 0, 0, 0.05)'
                }}
              >
                <PlayIcon style={{ 
                  width: '3rem', 
                  height: '3rem', 
                  color: '#6b7280', 
                  margin: '0 auto 1rem' 
                }} />
                <h3 style={{ 
                  fontSize: '1.5rem', 
                  fontWeight: '600', 
                  color: 'white', 
                  marginBottom: '0.5rem' 
                }}>No running tasks found.</h3>
                <p style={{ 
                  color: '#9CA3AF', 
                  fontSize: '1.125rem', 
                  marginBottom: '1.5rem' 
                }}>Deploy a team first, then create tasks to see them here.</p>
                <button
                  onClick={() => setActiveTab('deploy')}
                  style={{
                    display: 'inline-flex',
                    alignItems: 'center',
                    padding: '0.75rem 1.5rem',
                    borderRadius: '0.5rem',
                    fontSize: '1.125rem',
                    fontWeight: '500',
                    border: 'none',
                    cursor: 'pointer',
                    backgroundColor: '#00BFFF',
                    color: '#0D1A2E',
                    textDecoration: 'none'
                  }}
                >
                  <RocketLaunchIcon style={{ width: '0.875rem', height: '0.875rem', marginRight: '0.5rem' }} />
                  Deploy a New Team
                </button>
              </div>
            ) : (
              // Data Table for Running Tasks
              <div 
                className="rounded-lg shadow-lg overflow-hidden"
                style={{ backgroundColor: '#0D1A2E' }}
              >
                <div className="overflow-x-auto">
                  <table className="w-full">
                    <thead style={{ backgroundColor: '#1A3A69' }}>
                      <tr>
                        <th className="px-6 py-3 text-left text-xs font-medium text-gray-300 uppercase tracking-wider">
                          Task ID
                        </th>
                        <th className="px-6 py-3 text-left text-xs font-medium text-gray-300 uppercase tracking-wider">
                          Title
                        </th>
                        <th className="px-6 py-3 text-left text-xs font-medium text-gray-300 uppercase tracking-wider">
                          Status
                        </th>
                        <th className="px-6 py-3 text-left text-xs font-medium text-gray-300 uppercase tracking-wider">
                          Progress
                        </th>
                        <th className="px-6 py-3 text-left text-xs font-medium text-gray-300 uppercase tracking-wider">
                          Created At
                        </th>
                      </tr>
                    </thead>
                    <tbody className="divide-y divide-gray-700">
                      {runningTasks.map((task) => (
                        <tr key={task.task_id} className="hover:bg-gray-800/50">
                          <td className="px-6 py-4 whitespace-nowrap text-sm font-mono text-gray-400">
                            {task.task_id.split('-')[0]}...
                          </td>
                          <td className="px-6 py-4">
                            <div>
                              <div className="text-sm font-medium text-white">{task.title}</div>
                              <div className="text-sm text-gray-400">{task.description}</div>
                            </div>
                          </td>
                          <td className="px-6 py-4 whitespace-nowrap">
                            <span className="inline-flex px-2 py-1 text-xs font-semibold rounded-full bg-yellow-500/20 text-yellow-400">
                              {task.status}
                            </span>
                          </td>
                          <td className="px-6 py-4 whitespace-nowrap">
                            <div className="w-full bg-gray-700 rounded-full h-2">
                              <div 
                                className="bg-blue-400 h-2 rounded-full transition-all"
                                style={{ width: `${task.progress_percentage}%` }}
                              ></div>
                            </div>
                            <span className="text-xs text-gray-400 mt-1">{task.progress_percentage}%</span>
                          </td>
                          <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-400">
                            {new Date(task.created_at * 1000).toLocaleDateString()}
                          </td>
                        </tr>
                      ))}
                    </tbody>
                  </table>
                </div>
              </div>
            )}
          </div>
        )}

        {activeTab === 'results' && (
          <div>
            {tasksLoading ? (
              <div style={{ 
                display: 'flex', 
                alignItems: 'center', 
                justifyContent: 'center', 
                padding: '3rem 0' 
              }}>
                <div style={{
                  width: '2rem',
                  height: '2rem',
                  borderRadius: '50%',
                  border: '2px solid transparent',
                  borderTop: '2px solid #00BFFF',
                  animation: 'spin 1s linear infinite'
                }}></div>
                <span style={{ marginLeft: '0.75rem', color: '#8FA8CC', fontSize: '1.125rem' }}>Loading results...</span>
              </div>
            ) : completedTasks.length === 0 ? (
              // Empty State
              <div 
                style={{ 
                  backgroundColor: '#0D1A2E',
                  borderRadius: '0.5rem',
                  padding: '3rem',
                  textAlign: 'center' as const,
                  boxShadow: '0 10px 15px -3px rgba(0, 0, 0, 0.1), 0 4px 6px -2px rgba(0, 0, 0, 0.05)'
                }}
              >
                <DocumentTextIcon style={{ 
                  width: '3rem', 
                  height: '3rem', 
                  color: '#6b7280', 
                  margin: '0 auto 1rem' 
                }} />
                <h3 style={{ 
                  fontSize: '1.5rem', 
                  fontWeight: '600', 
                  color: 'white', 
                  marginBottom: '0.5rem' 
                }}>No completed results found.</h3>
                <p style={{ 
                  color: '#9CA3AF', 
                  fontSize: '1.125rem', 
                  marginBottom: '1.5rem' 
                }}>Complete some tasks to see results here.</p>
                <button
                  onClick={() => setActiveTab('deploy')}
                  style={{
                    display: 'inline-flex',
                    alignItems: 'center',
                    padding: '0.75rem 1.5rem',
                    borderRadius: '0.5rem',
                    fontSize: '1.125rem',
                    fontWeight: '500',
                    border: 'none',
                    cursor: 'pointer',
                    backgroundColor: '#00BFFF',
                    color: '#0D1A2E',
                    textDecoration: 'none'
                  }}
                >
                  <RocketLaunchIcon style={{ width: '0.875rem', height: '0.875rem', marginRight: '0.5rem' }} />
                  Deploy a New Team
                </button>
              </div>
            ) : (
              // Data Table for Results
              <div 
                className="rounded-lg shadow-lg overflow-hidden"
                style={{ backgroundColor: '#0D1A2E' }}
              >
                <div className="overflow-x-auto">
                  <table className="w-full">
                    <thead style={{ backgroundColor: '#1A3A69' }}>
                      <tr>
                        <th className="px-6 py-3 text-left text-xs font-medium text-gray-300 uppercase tracking-wider">
                          Task ID
                        </th>
                        <th className="px-6 py-3 text-left text-xs font-medium text-gray-300 uppercase tracking-wider">
                          Title
                        </th>
                        <th className="px-6 py-3 text-left text-xs font-medium text-gray-300 uppercase tracking-wider">
                          Status
                        </th>
                        <th className="px-6 py-3 text-left text-xs font-medium text-gray-300 uppercase tracking-wider">
                          Completed At
                        </th>
                        <th className="px-6 py-3 text-left text-xs font-medium text-gray-300 uppercase tracking-wider">
                          Actions
                        </th>
                      </tr>
                    </thead>
                    <tbody className="divide-y divide-gray-700">
                      {completedTasks.map((task) => (
                        <tr key={task.task_id} className="hover:bg-gray-800/50">
                          <td className="px-6 py-4 whitespace-nowrap text-sm font-mono text-gray-400">
                            {task.task_id.split('-')[0]}...
                          </td>
                          <td className="px-6 py-4">
                            <div>
                              <div className="text-sm font-medium text-white">{task.title}</div>
                              <div className="text-sm text-gray-400">{task.description}</div>
                            </div>
                          </td>
                          <td className="px-6 py-4 whitespace-nowrap">
                            <span className="inline-flex px-2 py-1 text-xs font-semibold rounded-full bg-green-500/20 text-green-400">
                              {task.status}
                            </span>
                          </td>
                          <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-400">
                            {task.completed_at ? new Date(task.completed_at * 1000).toLocaleDateString() : 'N/A'}
                          </td>
                          <td className="px-6 py-4 whitespace-nowrap text-sm">
                            <button
                              className="text-blue-400 hover:text-blue-300 font-medium"
                              onClick={() => {
                                // In a real app, this would open the result details
                                console.log('View result for task:', task.task_id);
                              }}
                            >
                              View Result
                            </button>
                          </td>
                        </tr>
                      ))}
                    </tbody>
                  </table>
                </div>
              </div>
            )}
          </div>
        )}
      </div>
    </div>
  );
};