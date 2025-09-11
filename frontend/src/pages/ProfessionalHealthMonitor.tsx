/**
 * MYCELIS Platform - System Health Monitor
 * Displays real-time health status of all platform components
 */

import React, { useState } from 'react';
import { ArrowPathIcon } from '@heroicons/react/24/outline';
import { StatusCard } from '../components/StatusCard';

interface ComponentStatus {
  name: string;
  status: 'healthy' | 'degraded' | 'unhealthy' | 'unavailable';
  response_time_ms: number;
  details: Record<string, any>;
  error: string;
}

interface HealthData {
  status: string;
  timestamp: number;
  service: string;
  version: string;
  environment: string;
  uptime_seconds: number;
  components: ComponentStatus[];
  summary: {
    healthy: number;
    degraded: number;
    unhealthy: number;
    unavailable: number;
  };
}

export const ProfessionalHealthMonitor: React.FC = () => {
  const [healthData, setHealthData] = useState<HealthData | null>(null);
  const [isLoading, setIsLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const fetchHealthData = async () => {
    setIsLoading(true);
    setError(null);
    
    try {
      const [healthResponse, teamsResponse] = await Promise.all([
        fetch('http://localhost:9000/api/v1/readyz'),
        fetch('http://localhost:9000/api/v1/teams').catch(() => null)
      ]);
      
      if (!healthResponse.ok) {
        throw new Error(`HTTP ${healthResponse.status}: ${healthResponse.statusText}`);
      }
      
      const healthData = await healthResponse.json();
      
      // Add team connectivity info if available
      if (teamsResponse && teamsResponse.ok) {
        const teamsData = await teamsResponse.json();
        healthData.teams = teamsData.teams || [];
      }
      
      setHealthData(healthData);
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Failed to fetch health data');
    } finally {
      setIsLoading(false);
    }
  };

  // Fetch data on component mount
  React.useEffect(() => {
    fetchHealthData();
  }, []);

  const handleRefresh = () => {
    fetchHealthData();
  };

  return (
    <div>
      {/* Header Section */}
      <div style={{ 
        display: 'flex', 
        alignItems: 'center', 
        justifyContent: 'space-between', 
        marginBottom: '2rem' 
      }}>
        <div>
          <h1 style={{ 
            fontSize: '3.5rem', 
            fontWeight: 'bold', 
            color: 'white', 
            marginBottom: '0.5rem',
            margin: 0
          }}>System Health Monitor</h1>
          <p style={{ 
            fontSize: '1.5rem', 
            color: '#8FA8CC', 
            margin: 0 
          }}>Real-time monitoring of all platform components and AI agents</p>
        </div>
        
        <button
          onClick={handleRefresh}
          disabled={isLoading}
          style={{
            display: 'flex',
            alignItems: 'center',
            gap: '0.5rem',
            padding: '0.75rem 1.5rem',
            backgroundColor: isLoading ? '#666' : '#1A3A69',
            color: '#ffffff',
            border: 'none',
            borderRadius: '0.5rem',
            fontSize: '1.125rem',
            fontWeight: '500',
            cursor: isLoading ? 'not-allowed' : 'pointer',
            opacity: isLoading ? 0.5 : 1,
            transition: 'background-color 0.2s ease'
          }}
          onMouseOver={(e) => {
            if (!isLoading) {
              (e.target as HTMLButtonElement).style.backgroundColor = '#00BFFF';
            }
          }}
          onMouseOut={(e) => {
            if (!isLoading) {
              (e.target as HTMLButtonElement).style.backgroundColor = '#1A3A69';
            }
          }}
        >
          <ArrowPathIcon 
            style={{ 
              width: '1rem', 
              height: '1rem',
              animation: isLoading ? 'spin 1s linear infinite' : 'none'
            }}
          />
          Refresh
        </button>
      </div>

      {/* Error State */}
      {error && (
        <div style={{ 
          padding: '1rem', 
          marginBottom: '2rem',
          backgroundColor: '#1f2937',
          border: '1px solid #ef4444',
          borderRadius: '0.5rem',
          color: '#ef4444'
        }}>
          <strong>Error loading health data:</strong> {error}
        </div>
      )}

      {/* Loading State */}
      {isLoading && !healthData && (
        <div style={{ 
          display: 'flex', 
          alignItems: 'center', 
          justifyContent: 'center', 
          padding: '3rem 0' 
        }}>
          <div style={{ 
            display: 'flex', 
            alignItems: 'center', 
            gap: '0.75rem' 
          }}>
            <ArrowPathIcon style={{ 
              width: '1.5rem', 
              height: '1.5rem', 
              color: '#00BFFF',
              animation: 'spin 1s linear infinite'
            }} />
            <span style={{ 
              color: '#8FA8CC', 
              fontSize: '1.125rem' 
            }}>Loading system health status...</span>
          </div>
        </div>
      )}

      {/* Health Status Cards */}
      {healthData && healthData.components && (
        <>
          {/* System Overview */}
          <div style={{ 
            marginBottom: '2rem',
            padding: '1.5rem',
            backgroundColor: '#0D1A2E',
            borderRadius: '0.75rem',
            border: '1px solid #2D4A6B'
          }}>
            <h2 style={{ 
              fontSize: '1.75rem', 
              fontWeight: '600', 
              color: 'white', 
              marginBottom: '1rem' 
            }}>System Overview</h2>
            
            <div style={{ 
              display: 'grid', 
              gridTemplateColumns: 'repeat(auto-fit, minmax(200px, 1fr))', 
              gap: '1rem' 
            }}>
              <div style={{ textAlign: 'center' }}>
                <div style={{ 
                  fontSize: '2rem', 
                  fontWeight: 'bold', 
                  color: healthData.status === 'healthy' ? '#22c55e' : '#ef4444',
                  marginBottom: '0.5rem'
                }}>
                  {healthData.status.toUpperCase()}
                </div>
                <div style={{ fontSize: '0.875rem', color: '#8FA8CC' }}>Overall Status</div>
              </div>
              
              <div style={{ textAlign: 'center' }}>
                <div style={{ 
                  fontSize: '2rem', 
                  fontWeight: 'bold', 
                  color: '#00BFFF',
                  marginBottom: '0.5rem'
                }}>
                  {healthData.summary.healthy}
                </div>
                <div style={{ fontSize: '0.875rem', color: '#8FA8CC' }}>Healthy Components</div>
              </div>
              
              <div style={{ textAlign: 'center' }}>
                <div style={{ 
                  fontSize: '2rem', 
                  fontWeight: 'bold', 
                  color: '#00BFFF',
                  marginBottom: '0.5rem'
                }}>
                  {Math.floor(healthData.uptime_seconds / 3600)}h
                </div>
                <div style={{ fontSize: '0.875rem', color: '#8FA8CC' }}>Uptime</div>
              </div>
              
              <div style={{ textAlign: 'center' }}>
                <div style={{ 
                  fontSize: '2rem', 
                  fontWeight: 'bold', 
                  color: '#00BFFF',
                  marginBottom: '0.5rem'
                }}>
                  {healthData.environment.toUpperCase()}
                </div>
                <div style={{ fontSize: '0.875rem', color: '#8FA8CC' }}>Environment</div>
              </div>
            </div>
          </div>

          {/* Component Status Cards */}
          <div style={{
            display: 'grid',
            gridTemplateColumns: 'repeat(auto-fit, minmax(350px, 1fr))',
            gap: '1.5rem',
            marginBottom: '2rem'
          }}>
            {healthData.components.map((component) => (
              <StatusCard key={component.name} component={component} />
            ))}
          </div>

          {/* AI Teams Connectivity Section */}
          {(healthData as any).teams && (
            <div style={{ 
              marginBottom: '2rem',
              padding: '1.5rem',
              backgroundColor: '#0D1A2E',
              borderRadius: '0.75rem',
              border: '1px solid #2D4A6B'
            }}>
              <h2 style={{ 
                fontSize: '1.75rem', 
                fontWeight: '600', 
                color: 'white', 
                marginBottom: '1rem' 
              }}>AI Teams & Agent Connectivity</h2>
              
              <div style={{ 
                display: 'grid', 
                gridTemplateColumns: 'repeat(auto-fit, minmax(300px, 1fr))', 
                gap: '1rem' 
              }}>
                {(healthData as any).teams.map((team: any) => (
                  <div key={team.team_id} style={{
                    backgroundColor: '#1A2B47',
                    border: '1px solid #2D4A6B',
                    borderRadius: '0.5rem',
                    padding: '1rem'
                  }}>
                    <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '0.75rem' }}>
                      <h3 style={{ fontSize: '1.125rem', fontWeight: '600', color: 'white', margin: 0 }}>
                        {team.name}
                      </h3>
                      <span style={{
                        padding: '0.25rem 0.75rem',
                        borderRadius: '9999px',
                        fontSize: '0.875rem',
                        fontWeight: '500',
                        backgroundColor: team.status === 'ready' ? '#dcfce7' : team.status === 'working' ? '#fef3c7' : '#fee2e2',
                        color: team.status === 'ready' ? '#166534' : team.status === 'working' ? '#92400e' : '#dc2626'
                      }}>
                        {team.status.charAt(0).toUpperCase() + team.status.slice(1)}
                      </span>
                    </div>
                    
                    <div style={{ fontSize: '0.875rem', color: '#8FA8CC', marginBottom: '0.5rem' }}>
                      <div>Type: <span style={{ color: '#00BFFF' }}>{team.team_type.replace('_', ' ')}</span></div>
                      <div>Agents: <span style={{ color: '#00BFFF' }}>{team.agents_count}</span></div>
                      <div>Provider: <span style={{ color: '#00BFFF' }}>{team.configuration?.ai_provider || 'N/A'}</span></div>
                      <div>Model: <span style={{ color: '#00BFFF' }}>{team.configuration?.model || 'N/A'}</span></div>
                    </div>
                    
                    {team.current_task && (
                      <div style={{ 
                        fontSize: '0.75rem', 
                        color: '#a78bfa', 
                        backgroundColor: '#1e1b4b',
                        padding: '0.5rem',
                        borderRadius: '0.25rem',
                        marginTop: '0.5rem'
                      }}>
                        Current Task: {team.current_task}
                      </div>
                    )}
                  </div>
                ))}
              </div>
              
              {(!((healthData as any).teams) || (healthData as any).teams.length === 0) && (
                <div style={{ 
                  textAlign: 'center', 
                  color: '#8FA8CC', 
                  fontSize: '1rem',
                  padding: '2rem'
                }}>
                  No AI teams currently deployed. Deploy teams from the Executive Brief page.
                </div>
              )}
            </div>
          )}
        </>
      )}

      {/* Add CSS animation for spinner */}
      <style>{`
        @keyframes spin {
          from { transform: rotate(0deg); }
          to { transform: rotate(360deg); }
        }
      `}</style>
    </div>
  );
};