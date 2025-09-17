/**
 * Professional Health Monitor page for comprehensive system status monitoring.
 *
 * Provides real-time monitoring of all platform components including database,
 * Redis, NATS, AI models, and other critical services. Features detailed health
 * metrics, response times, and status indicators for operational oversight.
 *
 * Key Features:
 * - Real-time health status monitoring with automatic refresh
 * - Component-specific health details and response time metrics
 * - Visual status indicators and alert notifications
 * - AI models availability and configuration monitoring
 * - Professional layout with MakeIntellex design system compliance
 * - Integration with health API services for live data
 * - Card-based UI components for consistent design
 *
 * @returns {JSX.Element} Professional health monitoring dashboard
 */

import React, { useState } from 'react';
import { ArrowPathIcon } from '@heroicons/react/24/outline';
import { StatusCard } from '../components/StatusCard';
import { Card, CardHeader, CardContent } from '../components/ui/Card';

interface ComponentStatus {
  name: string;
  status: 'healthy' | 'degraded' | 'unhealthy' | 'unavailable';
  response_time_ms: number;
  details: Record<string, any>;
  error: string;
}

interface HealthData {
  status: string;
  components: ComponentStatus[];
  summary: {
    healthy: number;
    degraded: number;
    unhealthy: number;
    unavailable: number;
  };
  timestamp: number;
}

export const ProfessionalHealthMonitor: React.FC = () => {
  const [healthData, setHealthData] = useState<HealthData | null>(null);
  const [isLoading, setIsLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const fetchHealthData = async () => {
    setIsLoading(true);
    setError(null);

    try {
      // Create AbortController for timeout control
      const controller = new AbortController();
      const timeoutId = setTimeout(() => controller.abort(), 30000); // 30 second timeout

      const healthResponse = await fetch('http://localhost:9000/api/v1/health/components', {
        signal: controller.signal,
        headers: {
          'Content-Type': 'application/json',
        },
      });

      clearTimeout(timeoutId);

      if (!healthResponse.ok) {
        throw new Error(`HTTP ${healthResponse.status}: ${healthResponse.statusText}`);
      }

      const healthData = await healthResponse.json();
      setHealthData(healthData);
    } catch (err) {
      if (err instanceof Error && err.name === 'AbortError') {
        setError('Request timed out - health check is taking longer than expected');
      } else {
        setError(err instanceof Error ? err.message : 'Failed to fetch health data');
      }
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
          <Card className="mb-8">
            <CardHeader>
              <h2 style={{
                fontSize: '1.75rem',
                fontWeight: '600',
                color: 'white',
                margin: 0
              }}>System Overview</h2>
            </CardHeader>
            <CardContent>
              <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4">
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
                    color: '#ef4444',
                    marginBottom: '0.5rem'
                  }}>
                    {healthData.summary.unhealthy}
                  </div>
                  <div style={{ fontSize: '0.875rem', color: '#8FA8CC' }}>Unhealthy Components</div>
                </div>

                <div style={{ textAlign: 'center' }}>
                  <div style={{
                    fontSize: '2rem',
                    fontWeight: 'bold',
                    color: '#00BFFF',
                    marginBottom: '0.5rem'
                  }}>
                    {healthData.components.length}
                  </div>
                  <div style={{ fontSize: '0.875rem', color: '#8FA8CC' }}>Total Components</div>
                </div>
              </div>
            </CardContent>
          </Card>

          {/* Component Status Cards */}
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6 mb-8">
            {healthData.components.map((component) => (
              <Card key={component.name}>
                <CardContent>
                  <StatusCard component={component} />
                </CardContent>
              </Card>
            ))}
          </div>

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