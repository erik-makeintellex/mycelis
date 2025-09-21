/**
 * Backend Connections Management Page
 *
 * Comprehensive interface for managing backend connections including:
 * - vLLM servers, Ollama installations, LM Studio, and External APIs
 * - Connection testing, health monitoring, and configuration management
 */

import React, { useState, useEffect } from 'react';
import { Plus, Server, Activity, AlertCircle, CheckCircle } from 'lucide-react';
import { Button } from '../components/ui/Button';
import { BackendConnectionCard } from '../components/backend/BackendConnectionCard';
import { CreateConnectionModal } from '../components/backend/CreateConnectionModal';
import { ConnectionFilterSidebar } from '../components/backend/ConnectionFilterSidebar';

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


// Mock data for development
const MOCK_CONNECTIONS: BackendConnection[] = [
  {
    connection_id: '1',
    name: 'Local Ollama Server',
    description: 'Development Ollama instance running locally',
    connection_type: 'ollama',
    host: 'localhost',
    port: 11434,
    is_active: true,
    health_status: 'healthy',
    last_health_check: '2024-01-20T15:30:00Z',
    available_models: [
      { model_id: 'llama2', display_name: 'Llama 2 7B', context_length: 4096, capabilities: ['chat', 'completion'] },
      { model_id: 'mistral', display_name: 'Mistral 7B', context_length: 8192, capabilities: ['chat', 'completion'] }
    ],
    avg_response_time_ms: 250,
    total_requests: 1543,
    successful_requests: 1521,
    failed_requests: 22,
    created_at: '2024-01-15T10:00:00Z',
    updated_at: '2024-01-20T15:30:00Z',
    created_by: 'admin'
  },
  {
    connection_id: '2',
    name: 'Production vLLM Cluster',
    description: 'High-performance vLLM cluster for production workloads',
    connection_type: 'vllm',
    host: '192.168.1.100',
    port: 8000,
    is_active: true,
    health_status: 'healthy',
    last_health_check: '2024-01-20T15:28:00Z',
    available_models: [
      { model_id: 'llama-2-70b-chat', display_name: 'Llama 2 70B Chat', context_length: 4096, capabilities: ['chat'] }
    ],
    avg_response_time_ms: 180,
    total_requests: 8932,
    successful_requests: 8901,
    failed_requests: 31,
    created_at: '2024-01-10T09:00:00Z',
    updated_at: '2024-01-20T15:28:00Z',
    created_by: 'admin'
  },
  {
    connection_id: '3',
    name: 'LM Studio Development',
    description: 'Local LM Studio for testing and development',
    connection_type: 'lm_studio',
    host: 'localhost',
    port: 1234,
    is_active: true,
    health_status: 'degraded',
    last_health_check: '2024-01-20T15:25:00Z',
    available_models: [
      { model_id: 'local-model', display_name: 'Local Model', context_length: 2048, capabilities: ['chat', 'tools'] }
    ],
    avg_response_time_ms: 450,
    total_requests: 234,
    successful_requests: 220,
    failed_requests: 14,
    created_at: '2024-01-18T14:00:00Z',
    updated_at: '2024-01-20T15:25:00Z',
    created_by: 'developer'
  },
  {
    connection_id: '4',
    name: 'Anthropic Claude API',
    description: 'External Anthropic Claude API connection',
    connection_type: 'external_api',
    base_url: 'https://api.anthropic.com',
    is_active: true,
    health_status: 'healthy',
    last_health_check: '2024-01-20T15:32:00Z',
    available_models: [
      { model_id: 'claude-3-sonnet', display_name: 'Claude 3 Sonnet', context_length: 100000, capabilities: ['chat', 'analysis'] },
      { model_id: 'claude-3-haiku', display_name: 'Claude 3 Haiku', context_length: 100000, capabilities: ['chat', 'analysis'] }
    ],
    avg_response_time_ms: 320,
    total_requests: 2156,
    successful_requests: 2148,
    failed_requests: 8,
    created_at: '2024-01-12T11:00:00Z',
    updated_at: '2024-01-20T15:32:00Z',
    created_by: 'admin'
  },
  {
    connection_id: '5',
    name: 'Staging vLLM Server',
    description: 'Staging environment for testing new models',
    connection_type: 'vllm',
    host: '192.168.1.101',
    port: 8000,
    is_active: false,
    health_status: 'down',
    last_health_check: '2024-01-20T14:45:00Z',
    available_models: [],
    avg_response_time_ms: undefined,
    total_requests: 45,
    successful_requests: 23,
    failed_requests: 22,
    created_at: '2024-01-19T16:00:00Z',
    updated_at: '2024-01-20T14:45:00Z',
    created_by: 'developer'
  }
];

export const BackendConnectionsPage: React.FC = () => {
  const [connections] = useState<BackendConnection[]>(MOCK_CONNECTIONS);
  const [filteredConnections, setFilteredConnections] = useState<BackendConnection[]>(MOCK_CONNECTIONS);
  const [selectedTypes, setSelectedTypes] = useState<string[]>(['all']);
  const [selectedStatuses, setSelectedStatuses] = useState<string[]>(['all']);
  const [isCreateModalOpen, setIsCreateModalOpen] = useState(false);
  const [searchTerm, setSearchTerm] = useState('');

  // Filter connections based on selected filters
  useEffect(() => {
    let filtered = connections;

    // Filter by search term
    if (searchTerm.trim()) {
      filtered = filtered.filter(conn =>
        conn.name.toLowerCase().includes(searchTerm.toLowerCase()) ||
        conn.description?.toLowerCase().includes(searchTerm.toLowerCase()) ||
        conn.connection_type.toLowerCase().includes(searchTerm.toLowerCase())
      );
    }

    // Filter by connection type
    if (!selectedTypes.includes('all') && selectedTypes.length > 0) {
      filtered = filtered.filter(conn => selectedTypes.includes(conn.connection_type));
    }

    // Filter by health status
    if (!selectedStatuses.includes('all') && selectedStatuses.length > 0) {
      filtered = filtered.filter(conn => selectedStatuses.includes(conn.health_status));
    }

    setFilteredConnections(filtered);
  }, [connections, selectedTypes, selectedStatuses, searchTerm]);

  const handleTypeToggle = (type: string) => {
    if (type === 'all') {
      if (selectedTypes.includes('all')) {
        setSelectedTypes([]);
      } else {
        setSelectedTypes(['all']);
      }
    } else {
      setSelectedTypes(prev => {
        const filtered = prev.filter(t => t !== 'all');
        if (filtered.includes(type)) {
          const newTypes = filtered.filter(t => t !== type);
          return newTypes.length === 0 ? ['all'] : newTypes;
        } else {
          return [...filtered, type];
        }
      });
    }
  };

  const handleStatusToggle = (status: string) => {
    if (status === 'all') {
      if (selectedStatuses.includes('all')) {
        setSelectedStatuses([]);
      } else {
        setSelectedStatuses(['all']);
      }
    } else {
      setSelectedStatuses(prev => {
        const filtered = prev.filter(s => s !== 'all');
        if (filtered.includes(status)) {
          const newStatuses = filtered.filter(s => s !== status);
          return newStatuses.length === 0 ? ['all'] : newStatuses;
        } else {
          return [...filtered, status];
        }
      });
    }
  };

  const handleCreateConnection = async (connectionData: any) => {
    // TODO: Integrate with backend API
    console.log('Creating connection:', connectionData);
    await new Promise(resolve => setTimeout(resolve, 2000));
  };

  const handleEditConnection = (connectionId: string) => {
    console.log('Edit connection:', connectionId);
  };

  const handleTestConnection = (connectionId: string) => {
    console.log('Test connection:', connectionId);
  };

  const handleDeleteConnection = (connectionId: string) => {
    console.log('Delete connection:', connectionId);
  };

  const getHealthIcon = (status: string) => {
    switch (status) {
      case 'healthy':
        return <CheckCircle className="h-4 w-4 text-green-400" />;
      case 'degraded':
        return <AlertCircle className="h-4 w-4 text-yellow-400" />;
      case 'down':
        return <AlertCircle className="h-4 w-4 text-red-400" />;
      default:
        return <Activity className="h-4 w-4 text-gray-400" />;
    }
  };

  const getStatusCounts = () => {
    return {
      healthy: connections.filter(c => c.health_status === 'healthy').length,
      degraded: connections.filter(c => c.health_status === 'degraded').length,
      down: connections.filter(c => c.health_status === 'down').length,
      unknown: connections.filter(c => c.health_status === 'unknown').length,
    };
  };

  const statusCounts = getStatusCounts();

  return (
    <div style={{ display: 'flex', minHeight: '100vh', width: '100%', position: 'relative' }}>
      {/* Filter Sidebar */}
      <div style={{
        width: '280px',
        backgroundColor: '#1A2B47',
        borderRight: '1px solid #374151',
        flexShrink: 0,
        height: '100vh'
      }}>
        <ConnectionFilterSidebar
          selectedTypes={selectedTypes}
          selectedStatuses={selectedStatuses}
          onTypeToggle={handleTypeToggle}
          onStatusToggle={handleStatusToggle}
          searchTerm={searchTerm}
          onSearchChange={setSearchTerm}
        />
      </div>

      {/* Main Content Area */}
      <div style={{
        flex: 1,
        display: 'flex',
        flexDirection: 'column',
        height: '100vh',
        overflow: 'hidden',
        transform: isCreateModalOpen ? 'translateX(-600px)' : 'translateX(0)',
        transition: 'transform 0.3s ease-in-out'
      }}>
        {/* Header */}
        <div className="bg-navy-medium border-b border-gray-700" style={{ padding: '24px' }}>
          <div className="flex items-center justify-between">
            <div>
              <h1 className="text-3xl font-bold text-text-primary">
                Backend Connections
              </h1>
              <p className="text-text-secondary mt-2 text-lg">
                Manage vLLM servers, Ollama installations, LM Studio, and external API connections
              </p>

              {/* Connection Statistics */}
              <div className="flex items-center space-x-6 mt-4">
                <div className="flex items-center space-x-2">
                  <span className="text-text-tertiary">Total:</span>
                  <span className="text-text-primary font-semibold">{filteredConnections.length}</span>
                </div>
                <div className="flex items-center space-x-2">
                  {getHealthIcon('healthy')}
                  <span className="text-green-400 font-medium">{statusCounts.healthy}</span>
                </div>
                <div className="flex items-center space-x-2">
                  {getHealthIcon('degraded')}
                  <span className="text-yellow-400 font-medium">{statusCounts.degraded}</span>
                </div>
                <div className="flex items-center space-x-2">
                  {getHealthIcon('down')}
                  <span className="text-red-400 font-medium">{statusCounts.down}</span>
                </div>
              </div>
            </div>
            <Button
              onClick={() => setIsCreateModalOpen(true)}
              className="flex items-center space-x-2 bg-blue-electric hover:bg-blue-electric/90 text-navy-deep"
              size="lg"
            >
              <Plus className="h-5 w-5" />
              <span>Add Connection</span>
            </Button>
          </div>
        </div>

        {/* Connection List */}
        <div style={{
          flex: 1,
          overflowY: 'auto',
          padding: '24px'
        }}>
          {filteredConnections.length > 0 ? (
            <div style={{
              display: 'flex',
              flexDirection: 'column',
              gap: '20px'
            }}>
              {filteredConnections.map((connection) => (
                <BackendConnectionCard
                  key={connection.connection_id}
                  connection={connection}
                  onEdit={handleEditConnection}
                  onTest={handleTestConnection}
                  onDelete={handleDeleteConnection}
                />
              ))}
            </div>
          ) : (
            <div className="flex flex-col items-center justify-center h-64 text-center">
              <div className="mb-4 p-4 rounded-full bg-navy-medium border border-gray-700">
                <Server className="h-12 w-12 text-text-tertiary" />
              </div>
              <h3 className="text-lg font-semibold text-text-primary mb-2">
                No backend connections found
              </h3>
              <p className="text-text-secondary mb-4">
                No connections match the selected filters.
              </p>
              <Button onClick={() => {
                setSelectedTypes(['all']);
                setSelectedStatuses(['all']);
                setSearchTerm('');
              }}>
                Show All Connections
              </Button>
            </div>
          )}
        </div>
      </div>

      {/* Create Connection Slide-out Panel */}
      <div style={{
        position: 'fixed',
        top: 0,
        right: isCreateModalOpen ? '0' : '-700px',
        width: '700px',
        height: '100vh',
        backgroundColor: '#0B1426',
        borderLeft: '1px solid #374151',
        transition: 'right 0.3s ease-in-out',
        zIndex: 50,
        display: 'flex',
        flexDirection: 'column',
        boxShadow: isCreateModalOpen ? '-10px 0 30px rgba(0, 0, 0, 0.3)' : 'none'
      }}>
        <CreateConnectionModal
          isOpen={isCreateModalOpen}
          onClose={() => setIsCreateModalOpen(false)}
          onCreateConnection={handleCreateConnection}
        />
      </div>

      {/* Backdrop */}
      {isCreateModalOpen && (
        <div
          style={{
            position: 'fixed',
            top: 0,
            left: 0,
            right: 0,
            bottom: 0,
            backgroundColor: 'rgba(0, 0, 0, 0.3)',
            zIndex: 40
          }}
          onClick={() => setIsCreateModalOpen(false)}
        />
      )}
    </div>
  );
};