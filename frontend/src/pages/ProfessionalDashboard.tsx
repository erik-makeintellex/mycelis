/**
 * MYCELIS Platform - Professional Dashboard Page
 * Implements Blueprint v1.0 specifications exactly
 */

import React from 'react';
import { Link } from 'react-router-dom';
import { 
  UserGroupIcon, 
  PlayIcon, 
  CheckCircleIcon,
  RocketLaunchIcon,
  ChartBarIcon
} from '@heroicons/react/24/outline';
import { useTeamsList, useTasksList } from '../hooks/useApi';

export const ProfessionalDashboard: React.FC = () => {
  const { data: teamsData, isLoading: teamsLoading } = useTeamsList({ page: 1, page_size: 100 });
  const { data: tasksData, isLoading: tasksLoading } = useTasksList({ page: 1, page_size: 100 });

  // Calculate metrics
  const activeTeams = teamsData?.total || 0;
  const runningTasks = tasksData?.tasks.filter(t => t.status === 'running').length || 0;
  const completedToday = tasksData?.tasks.filter(t => {
    const today = new Date().toDateString();
    const taskDate = new Date(t.updated_at * 1000).toDateString();
    return t.status === 'completed' && taskDate === today;
  }).length || 0;

  const isLoading = teamsLoading || tasksLoading;

  const metricCards = [
    {
      title: 'Active Teams',
      value: activeTeams,
      icon: UserGroupIcon,
    },
    {
      title: 'Running Tasks',
      value: runningTasks,
      icon: PlayIcon,
    },
    {
      title: 'Completed Today',
      value: completedToday,
      icon: CheckCircleIcon,
    },
  ];

  return (
    <div>
      {/* Header Section */}
      <div style={{ marginBottom: '2rem' }}>
        <h1 style={{ 
          fontSize: '3rem', 
          fontWeight: 'bold', 
          color: 'white', 
          marginBottom: '0.5rem' 
        }}>Dashboard</h1>
        <p style={{ color: '#8FA8CC', fontSize: '1.375rem' }}>Real-time overview of the MYCELIS platform.</p>
      </div>

      {/* Metric Cards Grid */}
      <div style={{
        display: 'grid',
        gridTemplateColumns: 'repeat(auto-fit, minmax(250px, 1fr))',
        gap: '1.5rem',
        marginBottom: '2rem'
      }}>
        {metricCards.map((card, index) => {
          const Icon = card.icon;
          return (
            <div
              key={index}
              style={{ 
                backgroundColor: '#0D1A2E',
                borderRadius: '0.5rem',
                padding: '1.5rem',
                boxShadow: '0 10px 15px -3px rgba(0, 0, 0, 0.1), 0 4px 6px -2px rgba(0, 0, 0, 0.05)'
              }}
            >
              <div style={{ 
                display: 'flex', 
                alignItems: 'center', 
                justifyContent: 'space-between' 
              }}>
                <div>
                  <p style={{ 
                    color: '#8FA8CC', 
                    fontSize: '1.25rem', 
                    fontWeight: '500' 
                  }}>{card.title}</p>
                  <p style={{ 
                    fontSize: '2.75rem', 
                    fontWeight: 'bold', 
                    color: 'white', 
                    marginTop: '0.5rem' 
                  }}>
                    {isLoading ? (
                      <div style={{
                        animation: 'pulse 2s cubic-bezier(0.4, 0, 0.6, 1) infinite',
                        backgroundColor: '#4b5563',
                        height: '2rem',
                        width: '3rem',
                        borderRadius: '0.25rem'
                      }}></div>
                    ) : (
                      card.value
                    )}
                  </p>
                </div>
                <div style={{ 
                  padding: '0.75rem', 
                  borderRadius: '0.5rem', 
                  backgroundColor: '#1A3A69' 
                }}>
                  <Icon className="w-6 h-6" style={{ color: '#00BFFF', width: '24px', height: '24px', minWidth: '24px', minHeight: '24px' }} />
                </div>
              </div>
            </div>
          );
        })}
      </div>

      {/* Quick Action Cards Grid */}
      <div style={{
        display: 'grid',
        gridTemplateColumns: 'repeat(auto-fit, minmax(400px, 1fr))',
        gap: '1.5rem',
        alignItems: 'stretch'
      }}>
        {/* Deploy AI Team Card */}
        <div
          style={{ 
            backgroundColor: '#0D1A2E',
            borderRadius: '0.5rem',
            padding: '2rem',
            boxShadow: '0 10px 15px -3px rgba(0, 0, 0, 0.1), 0 4px 6px -2px rgba(0, 0, 0, 0.05)',
            display: 'flex',
            flexDirection: 'column'
          }}
        >
          <div style={{ 
            display: 'flex', 
            alignItems: 'flex-start', 
            gap: '1rem',
            marginBottom: '1.5rem'
          }}>
            <div style={{ 
              padding: '0.75rem', 
              borderRadius: '0.5rem', 
              backgroundColor: '#1A3A69' 
            }}>
              <RocketLaunchIcon className="w-5 h-5" style={{ color: '#00BFFF', width: '20px', height: '20px', minWidth: '20px', minHeight: '20px' }} />
            </div>
            <div style={{ flex: 1 }}>
              <h3 style={{ 
                fontSize: '1.75rem', 
                fontWeight: '600', 
                color: 'white', 
                marginBottom: '0.5rem' 
              }}>Deploy an AI Team</h3>
              <p style={{ 
                color: '#8FA8CC', 
                fontSize: '1.125rem', 
                margin: 0
              }}>
                Create and deploy specialized AI teams for executive briefings and complex business analysis.
              </p>
            </div>
          </div>
          <div style={{ marginTop: 'auto' }}>
            <Link
              to="/executive-brief"
              style={{
                display: 'inline-flex',
                alignItems: 'center',
                padding: '0.5rem 1rem',
                borderRadius: '0.5rem',
                fontSize: '1.125rem',
                fontWeight: '500',
                textDecoration: 'none',
                backgroundColor: '#00BFFF',
                color: '#0D1A2E',
                transition: 'background-color 0.2s'
              }}
              onMouseOver={(e) => {
                e.currentTarget.style.backgroundColor = '#00A3FF';
              }}
              onMouseOut={(e) => {
                e.currentTarget.style.backgroundColor = '#00BFFF';
              }}
            >
              Deploy Team
              <RocketLaunchIcon className="w-4 h-4 ml-2" style={{ width: '16px', height: '16px', minWidth: '16px', minHeight: '16px' }} />
            </Link>
          </div>
        </div>

        {/* Monitor System Health Card */}
        <div
          style={{ 
            backgroundColor: '#0D1A2E',
            borderRadius: '0.5rem',
            padding: '2rem',
            boxShadow: '0 10px 15px -3px rgba(0, 0, 0, 0.1), 0 4px 6px -2px rgba(0, 0, 0, 0.05)',
            display: 'flex',
            flexDirection: 'column'
          }}
        >
          <div style={{ 
            display: 'flex', 
            alignItems: 'flex-start', 
            gap: '1rem',
            marginBottom: '1.5rem'
          }}>
            <div style={{ 
              padding: '0.75rem', 
              borderRadius: '0.5rem', 
              backgroundColor: '#1A3A69' 
            }}>
              <ChartBarIcon className="w-5 h-5" style={{ color: '#22c55e', width: '20px', height: '20px', minWidth: '20px', minHeight: '20px' }} />
            </div>
            <div style={{ flex: 1 }}>
              <h3 style={{ 
                fontSize: '1.75rem', 
                fontWeight: '600', 
                color: 'white', 
                marginBottom: '0.5rem' 
              }}>Monitor System Health</h3>
              <p style={{ 
                color: '#8FA8CC', 
                fontSize: '1.125rem', 
                margin: 0
              }}>
                Real-time monitoring of all platform components including database, AI models, and services.
              </p>
            </div>
          </div>
          <div style={{ marginTop: 'auto' }}>
            <Link
              to="/health"
              style={{
                display: 'inline-flex',
                alignItems: 'center',
                padding: '0.5rem 1rem',
                borderRadius: '0.5rem',
                fontSize: '1.125rem',
                fontWeight: '500',
                textDecoration: 'none',
                backgroundColor: '#22c55e',
                color: '#0D1A2E',
                transition: 'background-color 0.2s'
              }}
              onMouseOver={(e) => {
                e.currentTarget.style.backgroundColor = '#16a34a';
              }}
              onMouseOut={(e) => {
                e.currentTarget.style.backgroundColor = '#22c55e';
              }}
            >
              View Health Status
              <ChartBarIcon className="w-4 h-4 ml-2" style={{ width: '16px', height: '16px', minWidth: '16px', minHeight: '16px' }} />
            </Link>
          </div>
        </div>
      </div>
    </div>
  );
};