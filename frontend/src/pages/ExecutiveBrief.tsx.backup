/**
 * Executive Brief Page
 * Complete workflow for deploying Executive Briefing Teams and managing tasks
 */

import React, { useState } from 'react';
import { FileText, Users, Eye, Play, Square, Trash2 } from 'lucide-react';
import { useDeployTeam, useTeamsList, useCreateTask, useTasksList, useDeleteTeam, useCancelTask } from '../hooks/useApi';
import { TeamDeploymentForm } from '../components/TeamDeploymentForm';
import { TaskCreationForm } from '../components/TaskCreationForm';
import { TaskResults } from '../components/TaskResults';
import type { TeamStatus, TaskStatusInfo } from '../services/types';

export const ExecutiveBrief: React.FC = () => {
  const [activeTab, setActiveTab] = useState<'deploy' | 'teams' | 'tasks' | 'results'>('deploy');
  const [selectedTeam, setSelectedTeam] = useState<TeamStatus | null>(null);
  const [selectedTask, setSelectedTask] = useState<TaskStatusInfo | null>(null);

  // API hooks
  const { data: teamsData, refetch: refetchTeams } = useTeamsList({
    team_type_filter: 'executive_briefing'
  });
  
  const { data: tasksData, refetch: refetchTasks } = useTasksList({
    task_type_filter: 'executive_brief'
  });

  const deployTeam = useDeployTeam();
  const createTask = useCreateTask();
  const deleteTeam = useDeleteTeam();
  const cancelTask = useCancelTask();

  const handleDeployTeam = async (data: any) => {
    try {
      await deployTeam.mutateAsync({
        task_title: data.task_title || `${data.name} - Executive Brief`,
        task_description: data.description || 'Generate comprehensive executive briefing',
        task_type: 'executive_brief',
        team_name: data.name,
        team_type: 'executive_briefing',
        ai_provider: data.ai_provider,
        model_name: data.model_name,
        parameters: data.configuration || {},
      });
      setActiveTab('teams');
      refetchTeams();
    } catch (error) {
      console.error('Failed to deploy team:', error);
    }
  };

  const handleCreateTask = async (data: any) => {
    try {
      await createTask.mutateAsync({
        title: data.title,
        description: data.description,
        task_type: 'executive_brief',
        team_id: selectedTeam?.team_id,
        priority: data.priority,
        parameters: data.parameters,
        metadata: data.metadata,
      });
      setActiveTab('tasks');
      refetchTasks();
    } catch (error) {
      console.error('Failed to create task:', error);
    }
  };

  const handleDeleteTeam = async (teamId: string) => {
    if (window.confirm('Are you sure you want to delete this team? This action cannot be undone.')) {
      try {
        await deleteTeam.mutateAsync(teamId);
        refetchTeams();
      } catch (error) {
        console.error('Failed to delete team:', error);
      }
    }
  };

  const handleCancelTask = async (taskId: string) => {
    if (window.confirm('Are you sure you want to cancel this task?')) {
      try {
        await cancelTask.mutateAsync(taskId);
        refetchTasks();
      } catch (error) {
        console.error('Failed to cancel task:', error);
      }
    }
  };

  const tabs = [
    { id: 'deploy', name: 'Deploy Team', icon: Users },
    { id: 'teams', name: 'Teams', icon: Users },
    { id: 'tasks', name: 'Tasks', icon: FileText },
    { id: 'results', name: 'Results', icon: Eye },
  ];

  const completedTasks = tasksData?.tasks.filter(task => task.status === 'completed') || [];

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="text-center space-y-4">
        <div className="flex items-center justify-center space-x-3">
          <FileText className="w-8 h-8 text-blue-electric" />
          <h1 className="text-3xl font-bold text-primary">Executive Brief Workflow</h1>
        </div>
        <p className="text-lg text-secondary max-w-2xl mx-auto">
          Deploy specialized AI teams to generate comprehensive executive briefings. 
          Monitor progress and access results in real-time.
        </p>
      </div>

      {/* Tab Navigation */}
      <div className="flex justify-center">
        <nav className="flex space-x-1 bg-navy-deep/50 p-1 rounded-lg">
          {tabs.map((tab) => {
            const Icon = tab.icon;
            return (
              <button
                key={tab.id}
                onClick={() => setActiveTab(tab.id as any)}
                className={`flex items-center space-x-2 px-4 py-2 rounded-md text-sm font-medium transition-colors ${
                  activeTab === tab.id
                    ? 'bg-blue-electric text-navy-deep'
                    : 'text-secondary hover:text-primary'
                }`}
              >
                <Icon size={16} />
                <span>{tab.name}</span>
                {tab.id === 'teams' && teamsData?.total && (
                  <span className="bg-blue-electric/20 text-blue-electric px-2 py-0.5 rounded-full text-xs">
                    {teamsData.total}
                  </span>
                )}
                {tab.id === 'tasks' && tasksData?.total && (
                  <span className="bg-blue-electric/20 text-blue-electric px-2 py-0.5 rounded-full text-xs">
                    {tasksData.total}
                  </span>
                )}
                {tab.id === 'results' && completedTasks.length > 0 && (
                  <span className="bg-green-400/20 text-green-400 px-2 py-0.5 rounded-full text-xs">
                    {completedTasks.length}
                  </span>
                )}
              </button>
            );
          })}
        </nav>
      </div>

      {/* Tab Content */}
      <div className="max-w-4xl mx-auto">
        {activeTab === 'deploy' && (
          <div className="card">
            <h2 className="text-xl font-semibold text-primary mb-6">Deploy Executive Briefing Team</h2>
            <TeamDeploymentForm 
              onSubmit={handleDeployTeam}
              isLoading={deployTeam.isPending}
            />
          </div>
        )}

        {activeTab === 'teams' && (
          <div className="space-y-4">
            <div className="flex items-center justify-between">
              <h2 className="text-xl font-semibold text-primary">Active Teams</h2>
              <button
                onClick={() => setActiveTab('deploy')}
                className="btn btn-primary"
              >
                <Users size={16} />
                Deploy New Team
              </button>
            </div>

            {teamsData?.teams.length === 0 ? (
              <div className="card text-center py-12">
                <Users className="w-12 h-12 text-secondary mx-auto mb-4" />
                <h3 className="text-lg font-semibold text-primary mb-2">No Teams Deployed</h3>
                <p className="text-secondary mb-4">
                  Deploy your first Executive Briefing Team to get started.
                </p>
                <button
                  onClick={() => setActiveTab('deploy')}
                  className="btn btn-primary"
                >
                  Deploy Team
                </button>
              </div>
            ) : (
              <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                {teamsData?.teams.map((team) => (
                  <div key={team.team_id} className="card">
                    <div className="flex items-start justify-between mb-4">
                      <div>
                        <h3 className="font-semibold text-primary">{team.name}</h3>
                        <p className="text-sm text-secondary">{team.description || 'No description provided'}</p>
                      </div>
                      <div className={`status-indicator ${
                        team.status === 'ready' ? 'status-healthy' :
                        team.status === 'deploying' ? 'status-warning' :
                        'status-error'
                      }`}>
                        {team.status}
                      </div>
                    </div>

                    <div className="space-y-2 text-sm text-secondary mb-4">
                      <div className="flex justify-between">
                        <span>Agents:</span>
                        <span>{team.agents_count}</span>
                      </div>
                      <div className="flex justify-between">
                        <span>AI Provider:</span>
                        <span>{team.configuration.ai_provider}</span>
                      </div>
                      {team.current_task && (
                        <div className="flex justify-between">
                          <span>Current Task:</span>
                          <span className="text-blue-electric">{team.current_task}</span>
                        </div>
                      )}
                    </div>

                    <div className="flex space-x-2">
                      <button
                        onClick={() => {
                          setSelectedTeam(team);
                          setActiveTab('tasks');
                        }}
                        disabled={team.status !== 'ready'}
                        className="btn btn-primary flex-1 disabled:opacity-50 disabled:cursor-not-allowed"
                      >
                        <Play size={16} />
                        Create Task
                      </button>
                      <button
                        onClick={() => handleDeleteTeam(team.team_id)}
                        className="btn btn-secondary text-red-400 hover:text-red-300"
                      >
                        <Trash2 size={16} />
                      </button>
                    </div>
                  </div>
                ))}
              </div>
            )}
          </div>
        )}

        {activeTab === 'tasks' && (
          <div className="space-y-4">
            <div className="flex items-center justify-between">
              <h2 className="text-xl font-semibold text-primary">Executive Brief Tasks</h2>
              {selectedTeam && (
                <div className="text-sm text-secondary">
                  Assigned to: <span className="text-primary">{selectedTeam.name}</span>
                </div>
              )}
            </div>

            {selectedTeam && (
              <div className="card mb-6">
                <h3 className="text-lg font-semibold text-primary mb-4">Create New Task</h3>
                <TaskCreationForm
                  onSubmit={handleCreateTask}
                  isLoading={createTask.isPending}
                />
              </div>
            )}

            {tasksData?.tasks.length === 0 ? (
              <div className="card text-center py-12">
                <FileText className="w-12 h-12 text-secondary mx-auto mb-4" />
                <h3 className="text-lg font-semibold text-primary mb-2">No Tasks Created</h3>
                <p className="text-secondary mb-4">
                  {selectedTeam 
                    ? 'Create your first executive brief task.'
                    : 'Select a team first, then create tasks.'
                  }
                </p>
              </div>
            ) : (
              <div className="space-y-4">
                {tasksData?.tasks.map((task) => (
                  <div key={task.task_id} className="card">
                    <div className="flex items-start justify-between mb-4">
                      <div className="flex-1">
                        <h3 className="font-semibold text-primary">{task.title}</h3>
                        <p className="text-sm text-secondary mb-2">{task.description}</p>
                        
                        {task.current_step && (
                          <p className="text-sm text-blue-electric mb-2">
                            Current step: {task.current_step}
                          </p>
                        )}

                        {task.progress_percentage > 0 && (
                          <div className="mb-2">
                            <div className="flex justify-between text-sm text-secondary mb-1">
                              <span>Progress</span>
                              <span>{task.progress_percentage}%</span>
                            </div>
                            <div className="bg-navy-deep rounded-full h-2">
                              <div 
                                className="bg-blue-electric h-2 rounded-full transition-all"
                                style={{ width: `${task.progress_percentage}%` }}
                              />
                            </div>
                          </div>
                        )}
                      </div>

                      <div className="flex items-center space-x-2 ml-4">
                        <div className={`status-indicator ${
                          task.status === 'completed' ? 'status-healthy' :
                          task.status === 'running' ? 'status-warning' :
                          task.status === 'failed' ? 'status-error' :
                          'text-secondary'
                        }`}>
                          {task.status}
                        </div>

                        {task.status === 'running' && (
                          <button
                            onClick={() => handleCancelTask(task.task_id)}
                            className="btn btn-secondary text-red-400 hover:text-red-300 text-xs px-2 py-1"
                          >
                            <Square size={12} />
                          </button>
                        )}

                        {task.status === 'completed' && (
                          <button
                            onClick={() => {
                              setSelectedTask(task);
                              setActiveTab('results');
                            }}
                            className="btn btn-primary text-xs px-2 py-1"
                          >
                            <Eye size={12} />
                          </button>
                        )}
                      </div>
                    </div>

                    <div className="flex justify-between text-xs text-secondary">
                      <span>Priority: {task.priority}</span>
                      <span>Created: {new Date(task.created_at * 1000).toLocaleDateString()}</span>
                    </div>
                  </div>
                ))}
              </div>
            )}
          </div>
        )}

        {activeTab === 'results' && (
          <div className="space-y-4">
            <h2 className="text-xl font-semibold text-primary">Executive Brief Results</h2>
            
            {completedTasks.length === 0 ? (
              <div className="card text-center py-12">
                <Eye className="w-12 h-12 text-secondary mx-auto mb-4" />
                <h3 className="text-lg font-semibold text-primary mb-2">No Results Available</h3>
                <p className="text-secondary">
                  Complete some tasks to see results here.
                </p>
              </div>
            ) : (
              <TaskResults 
                tasks={completedTasks}
                selectedTask={selectedTask}
                onSelectTask={setSelectedTask}
              />
            )}
          </div>
        )}
      </div>
    </div>
  );
};