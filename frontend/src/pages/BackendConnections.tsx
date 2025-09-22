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
import { EditConnectionModal } from '../components/backend/EditConnectionModal';
import { ConnectionFilterSidebar } from '../components/backend/ConnectionFilterSidebar';
import { ollamaService } from '../services/ollamaService';
import backendConnectionsApi, { BackendConnection } from '../services/backendConnectionsApi';


// Real backend connections - using environment variable for host
const OLLAMA_HOST = import.meta.env.VITE_OLLAMA_HOST || '192.168.50.156';
const OLLAMA_PORT = parseInt(import.meta.env.VITE_OLLAMA_PORT || '11434');

const REAL_CONNECTIONS: BackendConnection[] = [
  {
    connection_id: 'ollama-network-1',
    name: 'Ollama Server',
    description: `Ollama instance running on ${OLLAMA_HOST}:${OLLAMA_PORT}`,
    connection_type: 'ollama',
    host: OLLAMA_HOST,
    port: OLLAMA_PORT,
    is_active: true,
    health_status: 'healthy',
    last_health_check: new Date().toISOString(),
    selected_model: {
      model_id: 'qwen2.5-coder:7b-instruct',
      display_name: 'Qwen2.5 Coder 7B Instruct',
      context_length: 32768,
      capabilities: ['chat', 'code', 'instruct']
    },
    available_models: [
      { model_id: 'qwen2.5-coder:7b-instruct', display_name: 'Qwen2.5 Coder 7B Instruct', context_length: 32768, capabilities: ['chat', 'code', 'instruct'] },
      { model_id: 'llama3.1:latest', display_name: 'Llama 3.1 8B', context_length: 128000, capabilities: ['chat', 'completion'] },
      { model_id: 'deepseek-coder-v2:16b', display_name: 'DeepSeek Coder v2 16B', context_length: 16384, capabilities: ['chat', 'code', 'completion'] },
      { model_id: 'qwen2.5-coder:32b', display_name: 'Qwen2.5 Coder 32B', context_length: 32768, capabilities: ['chat', 'code', 'instruct'] },
      { model_id: 'deepseek-r1:8b', display_name: 'DeepSeek R1 8B', context_length: 8192, capabilities: ['chat', 'reasoning'] },
      { model_id: 'qwen3:32b', display_name: 'Qwen3 32B', context_length: 32768, capabilities: ['chat', 'completion'] }
    ],
    avg_response_time_ms: 450,
    total_requests: 0,
    successful_requests: 0,
    failed_requests: 0,
    created_at: new Date().toISOString(),
    updated_at: new Date().toISOString(),
    created_by: 'system'
  }
];

export const BackendConnectionsPage: React.FC = () => {
  const [connections, setConnections] = useState<BackendConnection[]>([]);
  const [filteredConnections, setFilteredConnections] = useState<BackendConnection[]>([]);
  const [selectedTypes, setSelectedTypes] = useState<string[]>(['all']);
  const [selectedStatuses, setSelectedStatuses] = useState<string[]>(['all']);
  const [isCreateModalOpen, setIsCreateModalOpen] = useState(false);
  const [isEditModalOpen, setIsEditModalOpen] = useState(false);
  const [editingConnection, setEditingConnection] = useState<BackendConnection | null>(null);
  const [searchTerm, setSearchTerm] = useState('');
  const [isLoading, setIsLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  // Load connections from API
  const loadConnections = async () => {
    try {
      setIsLoading(true);
      setError(null);

      console.log('🔍 Loading connections from API...');
      const response = await backendConnectionsApi.getConnections();
      let connectionList = response.connections;

      console.log(`📊 Loaded ${connectionList.length} connections from database`);

      // If no connections exist, create a default Ollama connection as a fallback
      if (connectionList.length === 0) {
        console.log('📝 No connections found, creating default Ollama connection...');
        try {
          const defaultConnection = await backendConnectionsApi.createConnection({
            name: 'Ollama Server',
            description: `Ollama instance running on ${OLLAMA_HOST}:${OLLAMA_PORT}`,
            connection_type: 'ollama',
            host: OLLAMA_HOST,
            port: OLLAMA_PORT,
            is_active: true
          });
          connectionList = [defaultConnection];
          console.log('✅ Created default connection:', defaultConnection.connection_id);
        } catch (createError) {
          console.warn('⚠️ Could not create default connection:', createError);
        }
      }

      // Update connections with real-time health and model data
      const updatedConnections = await Promise.all(
        connectionList.map(async (connection) => {
          if (connection.connection_type === 'ollama' && connection.host && connection.port) {
            try {
              // Always try to fetch models first (works even if models aren't loaded)
              let availableModels = connection.available_models || [];
              try {
                const ollamaModels = await ollamaService.fetchModels(connection.host, connection.port);
                availableModels = ollamaModels.map(model => ollamaService.convertToInternalFormat(model));
                console.log(`📊 Fetched ${availableModels.length} models from ${connection.host}:${connection.port}`);
              } catch (modelError) {
                console.warn('Could not fetch models, using stored models:', modelError);
              }

              // Test health (this will determine if models are actually functional)
              const healthCheck = await ollamaService.testConnection(connection.host, connection.port);

              return {
                ...connection,
                health_status: healthCheck.status,
                last_health_check: new Date().toISOString(),
                available_models: availableModels, // Always include models, regardless of health
                avg_response_time_ms: healthCheck.response_time_ms,
                is_active: healthCheck.status === 'healthy' || healthCheck.status === 'degraded'
              };
            } catch (error) {
              console.error('Failed to update connection health:', error);
              return {
                ...connection,
                health_status: 'down' as const,
                is_active: false
              };
            }
          }
          return connection;
        })
      );

      setConnections(updatedConnections);
    } catch (err) {
      console.error('❌ Failed to load connections:', err);
      setError('Failed to load backend connections. Please check if the backend service is running.');
      // Fallback to using the static connections for demo purposes
      setConnections(REAL_CONNECTIONS);
    } finally {
      setIsLoading(false);
    }
  };

  // Initialize connections on component mount
  useEffect(() => {
    loadConnections();
  }, []);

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
    try {
      console.log('Creating connection:', connectionData);
      const newConnection = await backendConnectionsApi.createConnection(connectionData);
      console.log('✅ Created connection:', newConnection.connection_id);

      // Reload connections to get the latest data
      await loadConnections();
      setIsCreateModalOpen(false);
    } catch (error) {
      console.error('❌ Failed to create connection:', error);
      // Handle error - could show a toast notification
    }
  };

  const handleUpdateConnection = async (connectionId: string, updateData: Partial<BackendConnection>) => {
    try {
      console.log('Updating connection:', connectionId, updateData);

      // Convert the update data to the format expected by the API
      const apiUpdateData: any = {};
      if (updateData.name) apiUpdateData.name = updateData.name;
      if (updateData.description !== undefined) apiUpdateData.description = updateData.description;
      if (updateData.host) apiUpdateData.host = updateData.host;
      if (updateData.port) apiUpdateData.port = updateData.port;
      if (updateData.base_url) apiUpdateData.base_url = updateData.base_url;
      if (updateData.is_active !== undefined) apiUpdateData.is_active = updateData.is_active;

      // If there's a selected model, extract just the model_id
      if (updateData.selected_model) {
        apiUpdateData.selected_model_id = updateData.selected_model.model_id;
      }

      await backendConnectionsApi.updateConnection(connectionId, apiUpdateData);
      console.log('✅ Updated connection:', connectionId);

      // Reload connections to get the latest data
      await loadConnections();
      setIsEditModalOpen(false);
      setEditingConnection(null);
    } catch (error) {
      console.error('❌ Failed to update connection:', error);
      // Handle error - could show a toast notification
    }
  };

  const handleEditConnection = (connectionId: string) => {
    const connection = connections.find(c => c.connection_id === connectionId);
    if (connection) {
      setEditingConnection(connection);
      setIsEditModalOpen(true);
    }
  };

  const handleTestConnection = async (connectionId: string) => {
    const connection = connections.find(c => c.connection_id === connectionId);
    if (!connection) {
      console.error('❌ Connection not found:', connectionId);
      return;
    }

    console.log('🧪 Testing connection:', connectionId, 'host:', connection.host, 'port:', connection.port);

    if (connection.connection_type === 'ollama') {
      try {
        const healthCheck = await ollamaService.testConnection(connection.host!, connection.port!);

        console.log(`🧪 Health check result:`, healthCheck);

        // Update the connection with new health status
        const updatedConnections = connections.map(c =>
          c.connection_id === connectionId
            ? {
                ...c,
                health_status: healthCheck.status,
                last_health_check: new Date().toISOString(),
                avg_response_time_ms: healthCheck.response_time_ms,
                is_active: healthCheck.status === 'healthy' || healthCheck.status === 'degraded'
              }
            : c
        );

        setConnections(updatedConnections);

        console.log(`✅ Connection test complete: ${healthCheck.status}`, {
          connectionId,
          status: healthCheck.status,
          responseTime: healthCheck.response_time_ms,
          version: healthCheck.version
        });
      } catch (error) {
        console.error('Connection test failed:', error);
      }
    }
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
          <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', gap: '32px' }}>
            <div>
              <div className="flex items-center space-x-3 mb-2">
                <Server className="h-7 w-7 text-blue-electric" />
                <div>
                  <h1 className="text-3xl font-bold text-text-primary">
                    AI Backend Connections
                  </h1>
                  <p className="text-blue-electric text-sm font-medium -mt-1">
                    Connection Health & Status Monitor
                  </p>
                </div>
              </div>

              {/* Compact Status Overview */}
              <div className="flex items-center space-x-6 mt-3">
                <div className="flex items-center space-x-2">
                  <span className="text-text-tertiary text-sm">Total:</span>
                  <span className="text-text-primary font-semibold">{filteredConnections.length}</span>
                </div>
                <div className="flex items-center space-x-2">
                  {getHealthIcon('healthy')}
                  <span className="text-green-400 font-medium">{statusCounts.healthy} Healthy</span>
                </div>
                <div className="flex items-center space-x-2">
                  {getHealthIcon('degraded')}
                  <span className="text-yellow-400 font-medium">{statusCounts.degraded} Degraded</span>
                </div>
                <div className="flex items-center space-x-2">
                  {getHealthIcon('down')}
                  <span className="text-red-400 font-medium">{statusCounts.down} Down</span>
                </div>
              </div>
            </div>
            <div style={{ marginLeft: 'auto', paddingLeft: '24px' }}>
              <Button
                onClick={() => setIsCreateModalOpen(true)}
                variant="primary"
                size="md"
                style={{ padding: '0 24px', minWidth: '160px' }}
              >
                <Plus className="h-5 w-5 mr-2" />
                Add Connection
              </Button>
            </div>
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
              <Button
                onClick={() => {
                  setSelectedTypes(['all']);
                  setSelectedStatuses(['all']);
                  setSearchTerm('');
                }}
                variant="secondary"
              >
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

      {/* Edit Connection Slide-out Panel */}
      <div style={{
        position: 'fixed',
        top: 0,
        right: isEditModalOpen ? '0' : '-700px',
        width: '700px',
        height: '100vh',
        backgroundColor: '#0B1426',
        borderLeft: '1px solid #374151',
        transition: 'right 0.3s ease-in-out',
        zIndex: 50,
        display: 'flex',
        flexDirection: 'column',
        boxShadow: isEditModalOpen ? '-10px 0 30px rgba(0, 0, 0, 0.3)' : 'none'
      }}>
        <EditConnectionModal
          isOpen={isEditModalOpen}
          connection={editingConnection}
          onClose={() => {
            setIsEditModalOpen(false);
            setEditingConnection(null);
          }}
          onUpdateConnection={handleUpdateConnection}
        />
      </div>

      {/* Backdrop */}
      {(isCreateModalOpen || isEditModalOpen) && (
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
          onClick={() => {
            if (isCreateModalOpen) setIsCreateModalOpen(false);
            if (isEditModalOpen) {
              setIsEditModalOpen(false);
              setEditingConnection(null);
            }
          }}
        />
      )}
    </div>
  );
};