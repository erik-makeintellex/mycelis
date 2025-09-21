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
      <div style={{ margin: '28px', marginBottom: '32px' }}>
        <div className="flex items-start justify-between">
          <div className="flex items-start space-x-5">
            <div className="p-4 bg-blue-electric/20 rounded-xl border border-blue-electric/30 flex-shrink-0">
              {getConnectionTypeIcon(connection.connection_type)}
            </div>
            <div className="flex-1 min-w-0">
              <h3 className="text-2xl font-bold text-text-primary leading-tight" style={{ marginBottom: '24px' }}>
                {connection.name}
              </h3>
              <div className="grid grid-cols-1 gap-4">
                <div className="bg-navy-light/25 rounded-lg p-4 border border-gray-600/25">
                  <div className="flex items-center justify-between">
                    <div>
                      <span className="text-xs text-text-tertiary font-medium uppercase tracking-wider block mb-2">Connection Type</span>
                      <span className="text-base text-blue-electric font-semibold">
                        {getConnectionTypeLabel(connection.connection_type)}
                      </span>
                    </div>
                    <div className="text-right">
                      <span className="text-xs text-text-tertiary font-medium uppercase tracking-wider block mb-2">Health Status</span>
                      <div className="flex items-center space-x-2">
                        {getHealthIcon(connection.health_status)}
                        <span className={`text-base font-semibold capitalize ${getHealthStatusColor(connection.health_status)}`}>
                          {connection.health_status}
                        </span>
                      </div>
                    </div>
                    <div className="text-right">
                      <span className="text-xs text-text-tertiary font-medium uppercase tracking-wider block mb-2">Status</span>
                      <div className="flex items-center space-x-2">
                        <div className={`w-3 h-3 rounded-full ${connection.is_active ? 'bg-green-400' : 'bg-gray-500'}`} />
                        <span className={`text-base font-semibold ${connection.is_active ? 'text-green-400' : 'text-gray-500'}`}>
                          {connection.is_active ? 'Active' : 'Inactive'}
                        </span>
                      </div>
                    </div>
                  </div>
                </div>
              </div>
            </div>
          </div>
        </div>
      </div>

      {/* Main Content Flexbox - Two Columns */}
      <div style={{ margin: '0 28px 24px 28px' }}>
        <div style={{ display: 'flex', gap: '32px' }}>

          {/* Left Column */}
          <div style={{ flex: '1', minWidth: '0' }} className="space-y-6">
            {/* Description and Endpoint */}
            <div>
              {connection.description && (
                <div className="mb-4">
                  <span className="text-xs text-text-tertiary font-medium uppercase tracking-wider block mb-2">Description</span>
                  <p className="text-text-secondary text-sm leading-relaxed bg-navy-light/15 rounded-lg p-3 border border-gray-600/15">
                    {connection.description}
                  </p>
                </div>
              )}
              <div>
                <span className="text-xs text-text-tertiary font-medium uppercase tracking-wider block mb-2">Connection Endpoint</span>
                <div className="bg-navy-light/25 rounded-lg p-3 border border-gray-600/25">
                  <code className="text-blue-electric bg-blue-electric/15 px-3 py-2 rounded text-sm font-mono border border-blue-electric/20 block">
                    {endpoint}
                  </code>
                </div>
              </div>
            </div>

            {/* Performance Metrics */}
            <div>
              <span className="text-xs text-text-tertiary font-medium uppercase tracking-wider block mb-3">Performance Metrics</span>
              <div className="grid grid-cols-3 gap-3">
                <div className="bg-navy-light/20 rounded-lg p-3 text-center border border-gray-600/20">
                  <div className="text-xs text-text-tertiary font-medium mb-1">Response</div>
                  <div className="text-lg font-bold text-text-primary">
                    {connection.avg_response_time_ms ? `${connection.avg_response_time_ms}ms` : 'N/A'}
                  </div>
                </div>
                <div className="bg-navy-light/20 rounded-lg p-3 text-center border border-gray-600/20">
                  <div className="text-xs text-text-tertiary font-medium mb-1">Requests</div>
                  <div className="text-lg font-bold text-text-primary">
                    {connection.total_requests.toLocaleString()}
                  </div>
                </div>
                <div className="bg-navy-light/20 rounded-lg p-3 text-center border border-gray-600/20">
                  <div className="text-xs text-text-tertiary font-medium mb-1">Success</div>
                  <div className="text-lg font-bold text-green-400">
                    {successRate.toFixed(1)}%
                  </div>
                </div>
              </div>
            </div>

            {/* System Monitoring */}
            <div>
              <span className="text-xs text-text-tertiary font-medium uppercase tracking-wider block mb-3">System Monitoring</span>
              <div className="bg-navy-light/20 rounded-lg p-4 border border-gray-600/20">
                <div className="flex items-center space-x-3">
                  <Clock className="h-4 w-4 text-text-tertiary flex-shrink-0" />
                  <div>
                    <div className="text-xs text-text-tertiary font-medium">Last Health Check</div>
                    <div className="text-sm font-semibold text-text-secondary">
                      {connection.last_health_check
                        ? formatRelativeTime(connection.last_health_check)
                        : 'Never checked'
                      }
                    </div>
                  </div>
                </div>
              </div>
            </div>
          </div>

          {/* Right Column */}
          <div style={{ flex: '1', minWidth: '0' }}>
            {/* Selected Model */}
            <div>
              <span className="text-xs text-text-tertiary font-medium uppercase tracking-wider block mb-3">
                Active AI Model
              </span>
              {connection.selected_model ? (
                <div className="bg-navy-light/20 rounded-lg p-5 border border-gray-600/20">
                  <div className="bg-purple-400/15 rounded-lg p-4 border border-purple-400/25">
                    <div className="mb-4">
                      <div className="text-lg font-bold text-purple-400 mb-1">
                        {connection.selected_model.display_name}
                      </div>
                      <div className="text-xs text-text-tertiary">
                        {connection.selected_model.model_id}
                      </div>
                    </div>
                    <div className="space-y-4">
                      <div>
                        <span className="text-xs text-text-tertiary font-medium uppercase tracking-wider block mb-1">Context Window</span>
                        <div className="text-base font-semibold text-text-primary">
                          {connection.selected_model.context_length ? connection.selected_model.context_length.toLocaleString() : 'Unknown'} tokens
                        </div>
                      </div>
                      <div>
                        <span className="text-xs text-text-tertiary font-medium uppercase tracking-wider block mb-2">Capabilities</span>
                        <div className="flex flex-wrap gap-2">
                          {connection.selected_model.capabilities.map((capability, capIndex) => (
                            <span key={capIndex} className="text-xs px-2 py-1 bg-purple-400/20 text-purple-300 rounded border border-purple-400/30 font-medium">
                              {capability}
                            </span>
                          ))}
                        </div>
                      </div>
                    </div>
                  </div>
                </div>
              ) : (
                <div className="bg-navy-light/20 rounded-lg p-5 border border-gray-600/20">
                  <div className="text-text-tertiary text-base text-center">
                    No AI model selected for this connection
                  </div>
                  <div className="text-text-secondary text-sm text-center mt-2">
                    Edit connection to select a model from {connection.available_models.length} available options
                  </div>
                </div>
              )}
            </div>
          </div>
        </div>
      </div>

      {/* Action Buttons */}
      <div className="border-t border-gray-600" style={{ margin: '24px 28px 0 28px', paddingTop: '24px', paddingBottom: '28px' }}>
        <span className="text-xs text-text-tertiary font-medium uppercase tracking-wider block mb-4">Connection Actions</span>
        <div style={{ display: 'flex', gap: '20px', alignItems: 'center' }}>
          <Button
            onClick={() => onTest?.(connection.connection_id)}
            variant="success"
            size="md"
            disabled={!connection.is_active}
            style={{ flex: '1', minWidth: '120px' }}
          >
            <TestTube className="h-4 w-4 mr-2" />
            Test Connection
          </Button>
          <Button
            onClick={() => onEdit?.(connection.connection_id)}
            variant="secondary"
            size="md"
            style={{ flex: '1', minWidth: '120px' }}
          >
            <Edit3 className="h-4 w-4 mr-2" />
            Edit Configuration
          </Button>
          <Button
            onClick={() => onDelete?.(connection.connection_id)}
            variant="danger"
            size="md"
            style={{ padding: '0 20px', minWidth: '60px' }}
          >
            <Trash2 className="h-4 w-4" />
          </Button>
        </div>
      </div>
    </div>
  );
};