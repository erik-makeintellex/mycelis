/**
 * BackendConnectionCard - Display component for backend connections
 *
 * Shows connection details, health status, performance metrics,
 * and action buttons for each backend connection.
 */

import React from 'react';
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
  Database
} from 'lucide-react';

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
  const successRate = getSuccessRate(connection.successful_requests, connection.total_requests);
  const endpoint = connection.base_url || `${connection.host}:${connection.port}`;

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
      <div style={{ margin: '24px', marginBottom: '20px' }}>
        <div className="flex items-start justify-between">
          <div className="flex items-start space-x-3">
            <div className="p-2 bg-blue-electric/20 rounded-lg border border-blue-electric/30">
              {getConnectionTypeIcon(connection.connection_type)}
            </div>
            <div>
              <h3 className="text-xl font-semibold text-text-primary leading-tight">
                {connection.name}
              </h3>
              <div className="flex items-center space-x-3 mt-2">
                <span className="text-sm text-blue-electric font-medium px-2 py-1 bg-blue-electric/10 rounded-md">
                  {getConnectionTypeLabel(connection.connection_type)}
                </span>
                <div className="flex items-center space-x-2">
                  {getHealthIcon(connection.health_status)}
                  <span className={`text-sm font-medium capitalize ${getHealthStatusColor(connection.health_status)}`}>
                    {connection.health_status}
                  </span>
                </div>
                <div className={`w-2 h-2 rounded-full ${connection.is_active ? 'bg-green-400' : 'bg-gray-500'}`} />
                <span className={`text-sm ${connection.is_active ? 'text-green-400' : 'text-gray-500'}`}>
                  {connection.is_active ? 'Active' : 'Inactive'}
                </span>
              </div>
            </div>
          </div>
        </div>
      </div>

      {/* Description and Endpoint */}
      <div style={{ margin: '0 24px 20px 24px' }}>
        {connection.description && (
          <p className="text-text-secondary text-sm leading-relaxed mb-3">
            {connection.description}
          </p>
        )}
        <div className="flex items-center space-x-2 text-sm">
          <span className="text-text-tertiary">Endpoint:</span>
          <code className="text-blue-electric bg-blue-electric/10 px-2 py-1 rounded text-xs font-mono">
            {endpoint}
          </code>
        </div>
      </div>

      {/* Performance Metrics */}
      <div style={{ margin: '0 24px 20px 24px' }}>
        <h4 className="text-sm font-medium text-text-primary mb-3">Performance Metrics</h4>
        <div className="grid grid-cols-3 gap-4">
          <div className="text-center">
            <div className="text-lg font-bold text-text-primary">
              {connection.avg_response_time_ms ? `${connection.avg_response_time_ms}ms` : 'N/A'}
            </div>
            <div className="text-xs text-text-tertiary">Avg Response</div>
          </div>
          <div className="text-center">
            <div className="text-lg font-bold text-text-primary">
              {connection.total_requests.toLocaleString()}
            </div>
            <div className="text-xs text-text-tertiary">Total Requests</div>
          </div>
          <div className="text-center">
            <div className="text-lg font-bold text-green-400">
              {successRate.toFixed(1)}%
            </div>
            <div className="text-xs text-text-tertiary">Success Rate</div>
          </div>
        </div>
      </div>

      {/* Available Models */}
      <div style={{ margin: '0 24px 20px 24px' }}>
        <h4 className="text-sm font-medium text-text-primary mb-3">
          Available Models ({connection.available_models.length})
        </h4>
        {connection.available_models.length > 0 ? (
          <div className="flex flex-wrap gap-2">
            {connection.available_models.slice(0, 3).map((model, index) => (
              <span
                key={index}
                className="inline-flex items-center px-3 py-1.5 rounded-md text-xs font-medium bg-purple-400/20 text-purple-400 border border-purple-400/30"
                title={`Context: ${model.context_length || 'Unknown'} | Capabilities: ${model.capabilities.join(', ')}`}
              >
                {model.display_name}
              </span>
            ))}
            {connection.available_models.length > 3 && (
              <span className="inline-flex items-center px-3 py-1.5 rounded-md text-xs font-medium bg-gray-600/50 text-gray-300 border border-gray-500">
                +{connection.available_models.length - 3} more
              </span>
            )}
          </div>
        ) : (
          <div className="text-text-tertiary text-sm italic">No models available</div>
        )}
      </div>

      {/* Last Health Check */}
      <div style={{ margin: '0 24px 20px 24px' }}>
        <div className="flex items-center space-x-2 text-sm">
          <Clock className="h-4 w-4 text-text-tertiary" />
          <span className="text-text-tertiary">Last health check:</span>
          <span className="text-text-secondary">
            {connection.last_health_check
              ? formatRelativeTime(connection.last_health_check)
              : 'Never'
            }
          </span>
        </div>
      </div>

      {/* Action Buttons */}
      <div className="border-t border-gray-600" style={{ margin: '20px 24px 0 24px', paddingTop: '20px', paddingBottom: '24px' }}>
        <div className="flex space-x-3">
          <button
            onClick={() => onTest?.(connection.connection_id)}
            className="flex items-center justify-center space-x-2 px-4 py-2.5 bg-green-600 hover:bg-green-500 text-white text-sm rounded-md transition-colors flex-1 border border-green-500"
            disabled={!connection.is_active}
          >
            <TestTube className="h-4 w-4" />
            <span>Test</span>
          </button>
          <button
            onClick={() => onEdit?.(connection.connection_id)}
            className="flex items-center justify-center space-x-2 px-4 py-2.5 bg-gray-600 hover:bg-gray-500 text-white text-sm rounded-md transition-colors flex-1 border border-gray-500"
          >
            <Edit3 className="h-4 w-4" />
            <span>Edit</span>
          </button>
          <button
            onClick={() => onDelete?.(connection.connection_id)}
            className="flex items-center justify-center space-x-2 px-4 py-2.5 bg-red-600 hover:bg-red-500 text-white text-sm rounded-md transition-colors border border-red-500"
          >
            <Trash2 className="h-4 w-4" />
          </button>
        </div>
      </div>
    </div>
  );
};