/**
 * Dashboard Page
 * Main landing page with quick access to Executive Brief workflow
 */

import React from 'react';
import { Link } from 'react-router-dom';
import { FileText, Users, Activity, ArrowRight, Zap, Shield, Globe } from 'lucide-react';
import { useTeamsList, useTasksList } from '../hooks/useApi';

export const Dashboard: React.FC = () => {
  const { data: teamsData } = useTeamsList({ page: 1, page_size: 5 });
  const { data: tasksData } = useTasksList({ page: 1, page_size: 5 });

  const stats = [
    {
      name: 'Active Teams',
      value: teamsData?.total || 0,
      icon: Users,
      color: 'text-blue-electric',
      bg: 'bg-blue-electric/10',
    },
    {
      name: 'Running Tasks',
      value: tasksData?.tasks.filter(t => t.status === 'running').length || 0,
      icon: Activity,
      color: 'text-green-400',
      bg: 'bg-green-400/10',
    },
    {
      name: 'Completed Today',
      value: tasksData?.tasks.filter(t => t.status === 'completed').length || 0,
      icon: FileText,
      color: 'text-purple-400',
      bg: 'bg-purple-400/10',
    },
  ];

  const features = [
    {
      name: 'Executive Brief',
      description: 'Generate comprehensive executive briefings with AI-powered analysis',
      icon: FileText,
      href: '/executive-brief',
      color: 'text-blue-electric',
    },
    {
      name: 'Health Monitor',
      description: 'Real-time monitoring of all system components and services',
      icon: Activity,
      href: '/health',
      color: 'text-green-400',
    },
  ];

  return (
    <div className="space-y-8">
      {/* Hero Section - Enhanced */}
      <div className="text-center space-y-6 py-8">
        <div className="space-y-4">
          <h1 className="text-5xl font-bold text-primary leading-tight">
            Welcome to <span className="text-blue-electric bg-gradient-to-r from-blue-electric to-blue-nexus bg-clip-text text-transparent">MYCELIS</span>
          </h1>
          <p className="text-xl text-secondary max-w-3xl mx-auto leading-relaxed">
            Your self-hosted AI Workforce Platform. Deploy specialized AI teams, automate complex tasks, 
            and maintain complete data sovereignty with enterprise-grade security.
          </p>
        </div>
        <div className="flex flex-wrap justify-center gap-4 text-sm">
          <div className="flex items-center space-x-2 text-green-400">
            <div className="w-2 h-2 bg-green-400 rounded-full animate-pulse"></div>
            <span>System Operational</span>
          </div>
          <div className="flex items-center space-x-2 text-purple-400">
            <Zap size={16} />
            <span>AI-Powered</span>
          </div>
        </div>
      </div>

      {/* Key Features - Enhanced Cards */}
      <div className="space-y-4">
        <h2 className="text-2xl font-bold text-primary text-center">Platform Capabilities</h2>
        <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
          <div className="card text-center space-y-6 hover:scale-105 transition-transform group">
            <div className="relative">
              <div className="w-16 h-16 bg-blue-electric/10 rounded-2xl flex items-center justify-center mx-auto group-hover:bg-blue-electric/20 transition-colors">
                <Shield className="w-8 h-8 text-blue-electric" />
              </div>
              <div className="absolute -top-1 -right-1 w-4 h-4 bg-green-400 rounded-full animate-pulse"></div>
            </div>
            <div className="space-y-2">
              <h3 className="text-xl font-bold text-primary">Security First</h3>
              <p className="text-secondary text-sm leading-relaxed">
                Local models, air-gapped operation, and complete data sovereignty for enterprise security
              </p>
            </div>
          </div>
          
          <div className="card text-center space-y-6 hover:scale-105 transition-transform group">
            <div className="relative">
              <div className="w-16 h-16 bg-purple-500/10 rounded-2xl flex items-center justify-center mx-auto group-hover:bg-purple-500/20 transition-colors">
                <Zap className="w-8 h-8 text-purple-400" />
              </div>
              <div className="absolute -top-1 -right-1 w-4 h-4 bg-purple-400 rounded-full animate-pulse"></div>
            </div>
            <div className="space-y-2">
              <h3 className="text-xl font-bold text-primary">AI-Powered</h3>
              <p className="text-secondary text-sm leading-relaxed">
                Specialized AI teams that collaborate on complex business functions and workflows
              </p>
            </div>
          </div>
          
          <div className="card text-center space-y-6 hover:scale-105 transition-transform group">
            <div className="relative">
              <div className="w-16 h-16 bg-green-500/10 rounded-2xl flex items-center justify-center mx-auto group-hover:bg-green-500/20 transition-colors">
                <Globe className="w-8 h-8 text-green-400" />
              </div>
              <div className="absolute -top-1 -right-1 w-4 h-4 bg-green-400 rounded-full animate-pulse"></div>
            </div>
            <div className="space-y-2">
              <h3 className="text-xl font-bold text-primary">Self-Hosted</h3>
              <p className="text-secondary text-sm leading-relaxed">
                Deploy anywhere - on-premises, cloud, or hybrid infrastructure with full control
              </p>
            </div>
          </div>
        </div>
      </div>

      {/* Key Metrics - Enhanced Visual Hierarchy */}
      <div className="space-y-4">
        <h2 className="text-2xl font-bold text-primary">System Overview</h2>
        <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
          {stats.map((stat) => {
            const Icon = stat.icon;
            return (
              <div key={stat.name} className="card hover:scale-105 transition-transform">
                <div className="flex items-center justify-between">
                  <div className="flex items-center space-x-4">
                    <div className={`${stat.bg} ${stat.color} p-4 rounded-xl shadow-lg`}>
                      <Icon size={32} />
                    </div>
                    <div>
                      <p className="text-sm font-medium text-secondary uppercase tracking-wide">
                        {stat.name}
                      </p>
                      <p className="text-3xl font-bold text-primary mt-1">{stat.value}</p>
                    </div>
                  </div>
                  <div className={`w-2 h-16 rounded-full ${stat.color.replace('text-', 'bg-')}`} />
                </div>
              </div>
            );
          })}
        </div>
      </div>

      {/* Quick Actions */}
      <div className="space-y-4">
        <h2 className="text-2xl font-bold text-primary">Quick Actions</h2>
        <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
          {features.map((feature) => {
            const Icon = feature.icon;
            return (
              <Link
                key={feature.name}
                to={feature.href}
                className="card hover:border-blue-electric/40 transition-all group"
              >
                <div className="flex items-center justify-between">
                  <div className="flex items-start space-x-4">
                    <div className={`${feature.color} p-3 bg-white/5 rounded-lg`}>
                      <Icon size={24} />
                    </div>
                    <div>
                      <h3 className="text-lg font-semibold text-primary mb-2">
                        {feature.name}
                      </h3>
                      <p className="text-secondary">{feature.description}</p>
                    </div>
                  </div>
                  <ArrowRight 
                    size={20} 
                    className="text-secondary group-hover:text-blue-electric transition-colors" 
                  />
                </div>
              </Link>
            );
          })}
        </div>
      </div>

      {/* Recent Activity */}
      {((teamsData?.teams?.length || 0) > 0 || (tasksData?.tasks?.length || 0) > 0) && (
        <div className="grid grid-cols-1 lg:grid-cols-2 gap-8">
          {/* Recent Teams */}
          {(teamsData?.teams?.length || 0) > 0 && (
            <div className="space-y-4">
              <h2 className="text-xl font-bold text-primary">Recent Teams</h2>
              <div className="space-y-3">
                {(teamsData?.teams || []).slice(0, 5).map((team) => (
                  <div key={team.team_id} className="card">
                    <div className="flex items-center justify-between">
                      <div>
                        <h3 className="font-semibold text-primary">{team.name}</h3>
                        <p className="text-sm text-secondary">{team.team_type}</p>
                      </div>
                      <div className={`status-indicator ${
                        team.status === 'ready' ? 'status-healthy' :
                        team.status === 'deploying' ? 'status-warning' : 
                        'status-error'
                      }`}>
                        {team.status}
                      </div>
                    </div>
                  </div>
                ))}
              </div>
            </div>
          )}

          {/* Recent Tasks */}
          {(tasksData?.tasks?.length || 0) > 0 && (
            <div className="space-y-4">
              <h2 className="text-xl font-bold text-primary">Recent Tasks</h2>
              <div className="space-y-3">
                {(tasksData?.tasks || []).slice(0, 5).map((task) => (
                  <div key={task.task_id} className="card">
                    <div className="flex items-center justify-between">
                      <div>
                        <h3 className="font-semibold text-primary">{task.title}</h3>
                        <p className="text-sm text-secondary">{task.task_type}</p>
                        {task.progress_percentage > 0 && (
                          <div className="mt-2">
                            <div className="bg-navy-deep rounded-full h-2">
                              <div 
                                className="bg-blue-electric h-2 rounded-full transition-all"
                                style={{ width: `${task.progress_percentage}%` }}
                              />
                            </div>
                            <p className="text-xs text-secondary mt-1">
                              {task.progress_percentage}% complete
                            </p>
                          </div>
                        )}
                      </div>
                      <div className={`status-indicator ${
                        task.status === 'completed' ? 'status-healthy' :
                        task.status === 'running' ? 'status-warning' :
                        task.status === 'failed' ? 'status-error' :
                        'text-secondary'
                      }`}>
                        {task.status}
                      </div>
                    </div>
                  </div>
                ))}
              </div>
            </div>
          )}
        </div>
      )}
    </div>
  );
};