/**
 * BackendConnectionCard - Display component for backend connections
 *
 * Shows connection details, health status, performance metrics,
 * and action buttons for each backend connection.
 */

import React, { useState } from 'react';
import {
  Edit3,
  TestTube,
  Trash2,
  Server,
  Activity,
  Clock,
  CheckCircle,
  AlertCircle,
  XCircle,
  Globe,
  Cpu,
  Database,
  Loader2
} from 'lucide-react';
import { Button } from '../ui/Button';

interface BackendConnection {
  connection_id: string;
  name: string;
  description?: string;
  connection_type: 'vllm' | 'ollama' | 'lm_studio' | 'external_api';
  host?: string;
  port?: number;
  base_url?: string;
  is_active: boolean;
  health_status: 'healthy' | 'degraded' | 'down' | 'unknown';
  last_health_check?: string;
  selected_model?: {
    model_id: string;
    display_name: string;
    context_length?: number;
    capabilities: string[];
  };
  available_models: Array<{
    model_id: string;
    display_name: string;
    context_length?: number;
    capabilities: string[];
  }>;
  avg_response_time_ms?: number;
  total_requests: number;
  successful_requests: number;
  failed_requests: number;
  created_at: string;
  updated_at: string;
  created_by?: string;
}

interface BackendConnectionCardProps {
  connection: BackendConnection;
  onEdit?: (id: string) => void;
  onTest?: (id: string) => void;
  onDelete?: (id: string) => void;
  className?: string;
}

const getConnectionTypeIcon = (type: string) => {
  switch (type) {
    case 'vllm':
      return <Cpu className="h-5 w-5" />;
    case 'ollama':
      return <Server className="h-5 w-5" />;
    case 'lm_studio':
      return <Database className="h-5 w-5" />;
    case 'external_api':
      return <Globe className="h-5 w-5" />;
    default:
      return <Server className="h-5 w-5" />;
  }
};

const getConnectionTypeLabel = (type: string): string => {
  switch (type) {
    case 'vllm':
      return 'vLLM Server';
    case 'ollama':
      return 'Ollama';
    case 'lm_studio':
      return 'LM Studio';
    case 'external_api':
      return 'External API';
    default:
      return type;
  }
};

const getHealthIcon = (status: string) => {
  switch (status) {
    case 'healthy':
      return <CheckCircle className="h-4 w-4 text-green-400" />;
    case 'degraded':
      return <AlertCircle className="h-4 w-4 text-yellow-400" />;
    case 'down':
      return <XCircle className="h-4 w-4 text-red-400" />;
    default:
      return <Activity className="h-4 w-4 text-gray-400" />;
  }
};

const getHealthStatusColor = (status: string): string => {
  switch (status) {
    case 'healthy':
      return 'text-green-400';
    case 'degraded':
      return 'text-yellow-400';
    case 'down':
      return 'text-red-400';
    default:
      return 'text-gray-400';
  }
};


const formatRelativeTime = (dateString: string): string => {
  const date = new Date(dateString);
  const now = new Date();
  const diffMs = now.getTime() - date.getTime();
  const diffMinutes = Math.floor(diffMs / (1000 * 60));

  if (diffMinutes < 1) return 'Just now';
  if (diffMinutes < 60) return `${diffMinutes}m ago`;

  const diffHours = Math.floor(diffMinutes / 60);
  if (diffHours < 24) return `${diffHours}h ago`;

  const diffDays = Math.floor(diffHours / 24);
  return `${diffDays}d ago`;
};

const getSuccessRate = (successful: number, total: number): number => {
  if (total === 0) return 0;
  return (successful / total) * 100;
};

export const BackendConnectionCard: React.FC<BackendConnectionCardProps> = ({
  connection,
  onEdit,
  onTest,
  onDelete,
  className = ''
}) => {
  const [isTesting, setIsTesting] = useState(false);
  const successRate = getSuccessRate(connection.successful_requests, connection.total_requests);
  const endpoint = connection.base_url || `${connection.host}:${connection.port}`;

  const handleTestClick = async () => {
    if (!onTest || isTesting) return;

    setIsTesting(true);
    try {
      await onTest(connection.connection_id);
    } finally {
      setIsTesting(false);
    }
  };

  return (
    <div
      className={`bg-navy-medium rounded-lg shadow-xl hover:shadow-2xl transition-all duration-300 ${className}`}
      style={{
        border: '2px solid rgba(59, 130, 246, 0.3)',
        borderRadius: '12px',
        padding: '0'
      }}
      onMouseEnter={(e) => {
        e.currentTarget.style.border = '2px solid rgba(59, 130, 246, 0.8)';
      }}
      onMouseLeave={(e) => {
        e.currentTarget.style.border = '2px solid rgba(59, 130, 246, 0.3)';
      }}
    >
      {/* Header */}
      <div style={{ margin: '20px', marginBottom: '20px' }}>
        <div className="flex items-center justify-between">
          <div className="flex items-center space-x-4">
            <div className="p-3 bg-blue-electric/20 rounded-lg border border-blue-electric/30 flex-shrink-0">
              {getConnectionTypeIcon(connection.connection_type)}
            </div>
            <div>
              <h3 className="text-xl font-bold text-text-primary leading-tight" style={{ marginBottom: '8px' }}>
                {connection.name}
              </h3>
              <div className="flex items-center space-x-6">
                <div className="flex items-center space-x-2">
                  <span className="text-xs text-text-tertiary font-medium">Type:</span>
                  <span className="text-sm text-blue-electric font-semibold">
                    {getConnectionTypeLabel(connection.connection_type)}
                  </span>
                </div>
                <div className="flex items-center space-x-2">
                  {getHealthIcon(connection.health_status)}
                  <span className="text-xs text-text-tertiary font-medium">Health:</span>
                  <span className={`text-sm font-semibold capitalize ${getHealthStatusColor(connection.health_status)}`}>
                    {connection.health_status}
                  </span>
                </div>
                <div className="flex items-center space-x-2">
                  <div className={`w-2 h-2 rounded-full ${connection.is_active ? 'bg-green-400' : 'bg-gray-500'}`} />
                  <span className="text-xs text-text-tertiary font-medium">Status:</span>
                  <span className={`text-sm font-semibold ${connection.is_active ? 'text-green-400' : 'text-gray-500'}`}>
                    {connection.is_active ? 'Active' : 'Inactive'}
                  </span>
                </div>
              </div>
            </div>
          </div>
        </div>
      </div>

      {/* Main Content - Ultra Compact Layout */}
      <div style={{ margin: '0 20px 12px 20px' }}>
        <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '16px' }}>

          {/* Left Column */}
          <div style={{ display: 'flex', flexDirection: 'column', gap: '12px' }}>
            {/* Description */}
            {connection.description && (
              <div>
                <div style={{ fontSize: '11px', color: '#9CA3AF', fontWeight: '500', textTransform: 'uppercase', letterSpacing: '0.025em', marginBottom: '4px' }}>
                  Description
                </div>
                <div style={{ backgroundColor: 'rgba(30, 41, 59, 0.4)', border: '1px solid rgba(100, 116, 139, 0.2)', borderRadius: '6px', padding: '8px' }}>
                  <div style={{ color: '#D1D5DB', fontSize: '13px', lineHeight: '1.4', margin: '0' }}>
                    {connection.description}
                  </div>
                </div>
              </div>
            )}

            {/* Endpoint */}
            <div>
              <div style={{ fontSize: '11px', color: '#9CA3AF', fontWeight: '500', textTransform: 'uppercase', letterSpacing: '0.025em', marginBottom: '4px' }}>
                Endpoint
              </div>
              <div style={{ backgroundColor: 'rgba(30, 41, 59, 0.4)', border: '1px solid rgba(100, 116, 139, 0.2)', borderRadius: '6px', padding: '8px' }}>
                <code style={{ color: '#60A5FA', backgroundColor: 'rgba(96, 165, 250, 0.1)', padding: '2px 6px', borderRadius: '4px', fontSize: '12px', fontFamily: 'monospace', border: '1px solid rgba(96, 165, 250, 0.2)' }}>
                  {endpoint}
                </code>
              </div>
            </div>

            {/* Performance Metrics Compact Table */}
            <div>
              <div style={{ fontSize: '11px', color: '#9CA3AF', fontWeight: '500', textTransform: 'uppercase', letterSpacing: '0.025em', marginBottom: '4px' }}>
                Performance Metrics
              </div>
              <div style={{ backgroundColor: 'rgba(30, 41, 59, 0.4)', border: '1px solid rgba(100, 116, 139, 0.2)', borderRadius: '6px', padding: '8px' }}>
                <table style={{ width: '100%', fontSize: '12px', borderSpacing: '0' }}>
                  <tbody>
                    <tr>
                      <td style={{ color: '#9CA3AF', paddingBottom: '2px', width: '50%' }}>Response Time</td>
                      <td style={{ color: '#F9FAFB', fontWeight: '600', textAlign: 'right', paddingBottom: '2px' }}>
                        {connection.avg_response_time_ms ? `${connection.avg_response_time_ms}ms` : 'N/A'}
                      </td>
                    </tr>
                    <tr>
                      <td style={{ color: '#9CA3AF', paddingBottom: '2px' }}>Total Requests</td>
                      <td style={{ color: '#F9FAFB', fontWeight: '600', textAlign: 'right', paddingBottom: '2px' }}>{connection.total_requests}</td>
                    </tr>
                    <tr>
                      <td style={{ color: '#9CA3AF', paddingBottom: '2px' }}>Success Count</td>
                      <td style={{ color: '#34D399', fontWeight: '600', textAlign: 'right', paddingBottom: '2px' }}>{connection.successful_requests}</td>
                    </tr>
                    <tr>
                      <td style={{ color: '#9CA3AF' }}>Success Rate</td>
                      <td style={{ color: '#34D399', fontWeight: '600', textAlign: 'right' }}>{successRate.toFixed(1)}%</td>
                    </tr>
                  </tbody>
                </table>
              </div>
            </div>

            {/* Health Check */}
            <div style={{ display: 'flex', alignItems: 'center', gap: '6px' }}>
              <Clock className="h-3 w-3 text-gray-400" />
              <span style={{ fontSize: '11px', color: '#9CA3AF', fontWeight: '500' }}>Last Check:</span>
              <span style={{ fontSize: '12px', color: '#F9FAFB', fontWeight: '600' }}>
                {connection.last_health_check
                  ? formatRelativeTime(connection.last_health_check)
                  : 'Never checked'
                }
              </span>
            </div>
          </div>

          {/* Right Column - AI Model */}
          <div>
            <div style={{ fontSize: '11px', color: '#9CA3AF', fontWeight: '500', textTransform: 'uppercase', letterSpacing: '0.025em', marginBottom: '4px' }}>
              Active AI Model
            </div>
            {connection.selected_model ? (
              <div style={{ backgroundColor: 'rgba(147, 51, 234, 0.1)', border: '1px solid rgba(147, 51, 234, 0.25)', borderRadius: '6px', padding: '12px' }}>
                <div style={{ marginBottom: '8px' }}>
                  <div style={{ fontSize: '15px', fontWeight: 'bold', color: '#A855F7' }}>
                    {connection.selected_model.display_name}
                  </div>
                </div>
                <div style={{ display: 'flex', flexDirection: 'column', gap: '4px' }}>
                  <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
                    <span style={{ fontSize: '11px', color: '#9CA3AF' }}>Context Length</span>
                    <span style={{ fontSize: '12px', color: '#F9FAFB', fontWeight: '600' }}>
                      {connection.selected_model.context_length ? connection.selected_model.context_length.toLocaleString() : 'Unknown'} tokens
                    </span>
                  </div>
                  <div>
                    <div style={{ fontSize: '11px', color: '#9CA3AF', marginBottom: '3px' }}>
                      Capabilities
                    </div>
                    <div style={{ display: 'flex', flexWrap: 'wrap', gap: '3px' }}>
                      {connection.selected_model.capabilities.map((capability, capIndex) => (
                        <span key={capIndex} style={{ fontSize: '10px', padding: '2px 5px', backgroundColor: 'rgba(147, 51, 234, 0.2)', color: '#C084FC', borderRadius: '3px', border: '1px solid rgba(147, 51, 234, 0.3)' }}>
                          {capability}
                        </span>
                      ))}
                    </div>
                  </div>
                </div>
              </div>
            ) : (
              <div style={{ backgroundColor: 'rgba(30, 41, 59, 0.4)', border: '1px solid rgba(100, 116, 139, 0.2)', borderRadius: '6px', padding: '12px', textAlign: 'center' }}>
                <div style={{ color: '#9CA3AF', fontSize: '13px', marginBottom: '4px' }}>
                  No model selected
                </div>
                <div style={{ color: '#6B7280', fontSize: '11px' }}>
                  {connection.available_models.length} models available
                </div>
              </div>
            )}
          </div>
        </div>
      </div>

      {/* Degraded Status Warning */}
      {connection.health_status === 'degraded' && (
        <div style={{
          margin: '0 20px 12px 20px',
          backgroundColor: 'rgba(245, 158, 11, 0.1)',
          border: '1px solid rgba(245, 158, 11, 0.3)',
          borderRadius: '6px',
          padding: '8px 12px'
        }}>
          <div style={{
            display: 'flex',
            alignItems: 'center',
            gap: '6px',
            color: '#F59E0B',
            fontSize: '11px',
            fontWeight: '600'
          }}>
            <AlertCircle className="h-3 w-3" />
            Service is running but no models are available for inference
          </div>
        </div>
      )}

      {/* Action Buttons */}
      <div style={{ borderTop: '1px solid #4B5563', margin: '12px 20px 0 20px', paddingTop: '12px', paddingBottom: '16px' }}>
        <div style={{ display: 'flex', gap: '8px', alignItems: 'center' }}>
          <Button
            onClick={handleTestClick}
            variant="success"
            size="sm"
            disabled={!connection.is_active || isTesting}
            style={{ flex: '1', minWidth: '100px', fontSize: '12px', padding: '8px 12px' }}
          >
            {isTesting ? (
              <>
                <Loader2 className="h-3 w-3 mr-1 animate-spin" />
                Testing...
              </>
            ) : (
              <>
                <TestTube className="h-3 w-3 mr-1" />
                Test
              </>
            )}
          </Button>
          <Button
            onClick={() => onEdit?.(connection.connection_id)}
            variant="secondary"
            size="sm"
            style={{ flex: '1', minWidth: '100px', fontSize: '12px', padding: '8px 12px' }}
          >
            <Edit3 className="h-3 w-3 mr-1" />
            Edit
          </Button>
          <Button
            onClick={() => onDelete?.(connection.connection_id)}
            variant="danger"
            size="sm"
            style={{ padding: '8px 12px', minWidth: '40px', fontSize: '12px' }}
          >
            <Trash2 className="h-3 w-3" />
          </Button>
        </div>
      </div>
    </div>
  );
};