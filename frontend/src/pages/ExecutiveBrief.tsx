/**
 * Executive Brief Page
 * Complete workflow for deploying Executive Briefing Teams and managing tasks
 */

import React, { useState } from 'react';
import { useDeployTeam, useTeamsList, useCreateTask, useTasksList, useDeleteTeam, useCancelTask } from '../hooks/useApi';
import { ExecutiveBriefHeader } from '../components/executive/ExecutiveBriefHeader';
import { ExecutiveBriefTabs } from '../components/executive/ExecutiveBriefTabs';
import { DeploySection } from '../components/executive/DeploySection';
import { TeamsSection } from '../components/executive/TeamsSection';
import { TasksSection } from '../components/executive/TasksSection';
import { ResultsSection } from '../components/executive/ResultsSection';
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

  const handleCreateTaskForTeam = (team: TeamStatus) => {
    setSelectedTeam(team);
    setActiveTab('tasks');
  };

  const handleViewResults = (task: TaskStatusInfo) => {
    setSelectedTask(task);
    setActiveTab('results');
  };

  const completedTasks = tasksData?.tasks.filter(task => task.status === 'completed') || [];

  return (
    <div className="space-y-6">
      <ExecutiveBriefHeader />

      <ExecutiveBriefTabs
        activeTab={activeTab}
        onTabChange={setActiveTab}
        teamsCount={teamsData?.total}
        tasksCount={tasksData?.total}
        resultsCount={completedTasks.length}
      />

      <div className="max-w-4xl mx-auto">
        {activeTab === 'deploy' && (
          <DeploySection
            onSubmit={handleDeployTeam}
            isLoading={deployTeam.isPending}
          />
        )}

        {activeTab === 'teams' && (
          <TeamsSection
            teams={teamsData?.teams || []}
            onCreateTask={handleCreateTaskForTeam}
            onDeleteTeam={handleDeleteTeam}
            onDeployNew={() => setActiveTab('deploy')}
          />
        )}

        {activeTab === 'tasks' && (
          <TasksSection
            tasks={tasksData?.tasks || []}
            selectedTeam={selectedTeam}
            onCreateTask={handleCreateTask}
            onCancelTask={handleCancelTask}
            onViewResults={handleViewResults}
            isCreatingTask={createTask.isPending}
          />
        )}

        {activeTab === 'results' && (
          <ResultsSection
            completedTasks={completedTasks}
            selectedTask={selectedTask}
            onSelectTask={setSelectedTask}
          />
        )}
      </div>
    </div>
  );
};