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
import { useDeployTeam, useTeamsList, useTasksList } from '../hooks/useApi';
import { ExecutiveBriefHeader } from '../components/ExecutiveBriefHeader';
import { ExecutiveBriefTabs, TabType } from '../components/ExecutiveBriefTabs';
import { DeployTab } from '../components/DeployTab';
import { ActiveTeamsTab } from '../components/ActiveTeamsTab';
import { TasksTab } from '../components/TasksTab';

export const ProfessionalExecutiveBrief: React.FC = () => {
  const [activeTab, setActiveTab] = useState<TabType>('deploy');
  const [deploymentError, setDeploymentError] = useState<string | null>(null);
  const navigate = useNavigate();

  const { data: teamsData, isLoading: teamsLoading, refetch: refetchTeams } = useTeamsList({
    team_type_filter: 'executive_briefing'
  });

  const { data: tasksData, isLoading: tasksLoading } = useTasksList({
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

  const handleViewResult = (taskId: string) => {
    console.log('View result for task:', taskId);
    // In a real app, this would navigate to detailed results or open a modal
  };

  const runningTasks = tasksData?.tasks.filter(task => task.status === 'running') || [];
  const completedTasks = tasksData?.tasks.filter(task => task.status === 'completed') || [];

  return (
    <div>
      <ExecutiveBriefHeader />

      <ExecutiveBriefTabs
        activeTab={activeTab}
        onTabChange={setActiveTab}
        teamsCount={teamsData?.total || 0}
        runningTasksCount={runningTasks.length}
        completedTasksCount={completedTasks.length}
      />

      <div>
        {activeTab === 'deploy' && (
          <DeployTab
            onSubmit={handleDeployTeam}
            isLoading={deployTeam.isPending}
            error={deploymentError}
          />
        )}

        {activeTab === 'active-teams' && (
          <ActiveTeamsTab
            teams={teamsData?.teams || []}
            isLoading={teamsLoading}
            onDeployClick={() => setActiveTab('deploy')}
          />
        )}

        {activeTab === 'running-tasks' && (
          <TasksTab
            tasks={runningTasks}
            isLoading={tasksLoading}
            tabType="running"
            onDeployClick={() => setActiveTab('deploy')}
          />
        )}

        {activeTab === 'results' && (
          <TasksTab
            tasks={completedTasks}
            isLoading={tasksLoading}
            tabType="results"
            onDeployClick={() => setActiveTab('deploy')}
            onViewResult={handleViewResult}
          />
        )}
      </div>
    </div>
  );
};