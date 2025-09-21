/**
 * ConnectionFilterSidebar - Filter controls for backend connections
 *
 * Provides filtering by:
 * - Connection type (vLLM, Ollama, LM Studio, External API)
 * - Health status (Healthy, Degraded, Down, Unknown)
 * - Search functionality
 */

import React from 'react';
import { Search } from 'lucide-react';

interface ConnectionFilterSidebarProps {
  selectedTypes: string[];
  selectedStatuses: string[];
  onTypeToggle: (type: string) => void;
  onStatusToggle: (status: string) => void;
  searchTerm: string;
  onSearchChange: (term: string) => void;
}

const CONNECTION_TYPES = [
  { value: 'vllm', label: 'vLLM Server', description: 'High-performance inference server' },
  { value: 'ollama', label: 'Ollama', description: 'Local model runner' },
  { value: 'lm_studio', label: 'LM Studio', description: 'Desktop AI application' },
  { value: 'external_api', label: 'External API', description: 'Cloud API providers' }
];

const HEALTH_STATUSES = [
  { value: 'healthy', label: 'Healthy', color: 'text-green-400' },
  { value: 'degraded', label: 'Degraded', color: 'text-yellow-400' },
  { value: 'down', label: 'Down', color: 'text-red-400' },
  { value: 'unknown', label: 'Unknown', color: 'text-gray-400' }
];

export const ConnectionFilterSidebar: React.FC<ConnectionFilterSidebarProps> = ({
  selectedTypes,
  selectedStatuses,
  onTypeToggle,
  onStatusToggle,
  searchTerm,
  onSearchChange
}) => {
  const isAllTypesSelected = selectedTypes.includes('all');
  const isAllStatusesSelected = selectedStatuses.includes('all');

  return (
    <div style={{ height: '100%', padding: '24px', display: 'flex', flexDirection: 'column', overflowY: 'auto' }}>
      {/* Search */}
      <div style={{ marginBottom: '32px' }}>
        <label style={{
          display: 'block',
          fontSize: '18px',
          fontWeight: '600',
          color: '#FFFFFF',
          marginBottom: '12px'
        }}>
          Search Connections
        </label>
        <div style={{ position: 'relative' }}>
          <Search className="absolute left-3 top-1/2 transform -translate-y-1/2 h-4 w-4 text-gray-400" />
          <input
            type="text"
            placeholder="Search by name, description, or type..."
            value={searchTerm}
            onChange={(e) => onSearchChange(e.target.value)}
            style={{
              width: '100%',
              paddingLeft: '40px',
              paddingRight: '12px',
              paddingTop: '12px',
              paddingBottom: '12px',
              fontSize: '14px',
              fontWeight: '500',
              border: '2px solid #4B5563',
              backgroundColor: '#1E3A5F',
              borderRadius: '8px',
              color: '#FFFFFF',
              outline: 'none'
            }}
            onFocus={(e) => e.target.style.borderColor = '#00BFFF'}
            onBlur={(e) => e.target.style.borderColor = '#4B5563'}
          />
        </div>
      </div>

      {/* Connection Types Filter */}
      <div style={{ marginBottom: '32px' }}>
        <h2 style={{
          fontSize: '18px',
          fontWeight: '600',
          color: '#FFFFFF',
          marginBottom: '16px'
        }}>
          Connection Type
        </h2>

        <div style={{ display: 'flex', flexDirection: 'column', gap: '8px' }}>
          {/* All Types */}
          <div style={{ width: '100%' }}>
            <label style={{
              display: 'flex',
              alignItems: 'center',
              gap: '12px',
              padding: '12px',
              borderRadius: '8px',
              cursor: 'pointer',
              backgroundColor: 'transparent',
              transition: 'background-color 0.2s'
            }}
            onMouseEnter={(e) => e.currentTarget.style.backgroundColor = 'rgba(11, 20, 38, 0.5)'}
            onMouseLeave={(e) => e.currentTarget.style.backgroundColor = 'transparent'}
            >
              <input
                type="checkbox"
                checked={isAllTypesSelected}
                onChange={() => onTypeToggle('all')}
                style={{
                  width: '16px',
                  height: '16px',
                  accentColor: '#00BFFF',
                  cursor: 'pointer'
                }}
              />
              <span style={{
                color: '#FFFFFF',
                fontWeight: '500',
                fontSize: '14px'
              }}>
                All Types
              </span>
            </label>
          </div>

          {/* Individual Types */}
          {CONNECTION_TYPES.map((type) => {
            const isChecked = selectedTypes.includes(type.value);

            return (
              <div key={type.value} style={{ width: '100%' }}>
                <label style={{
                  display: 'flex',
                  alignItems: 'flex-start',
                  gap: '12px',
                  padding: '12px',
                  borderRadius: '8px',
                  cursor: 'pointer',
                  backgroundColor: 'transparent',
                  transition: 'background-color 0.2s'
                }}
                onMouseEnter={(e) => e.currentTarget.style.backgroundColor = 'rgba(11, 20, 38, 0.5)'}
                onMouseLeave={(e) => e.currentTarget.style.backgroundColor = 'transparent'}
                >
                  <input
                    type="checkbox"
                    checked={isChecked}
                    onChange={() => onTypeToggle(type.value)}
                    style={{
                      width: '16px',
                      height: '16px',
                      accentColor: '#00BFFF',
                      cursor: 'pointer',
                      marginTop: '2px'
                    }}
                  />
                  <div style={{ flex: 1 }}>
                    <span style={{
                      color: '#FFFFFF',
                      fontWeight: '500',
                      fontSize: '14px',
                      display: 'block'
                    }}>
                      {type.label}
                    </span>
                    <span style={{
                      color: '#9CA3AF',
                      fontSize: '12px',
                      lineHeight: '1.4',
                      marginTop: '2px',
                      display: 'block'
                    }}>
                      {type.description}
                    </span>
                  </div>
                </label>
              </div>
            );
          })}
        </div>
      </div>

      {/* Health Status Filter */}
      <div>
        <h2 style={{
          fontSize: '18px',
          fontWeight: '600',
          color: '#FFFFFF',
          marginBottom: '16px'
        }}>
          Health Status
        </h2>

        <div style={{ display: 'flex', flexDirection: 'column', gap: '8px' }}>
          {/* All Statuses */}
          <div style={{ width: '100%' }}>
            <label style={{
              display: 'flex',
              alignItems: 'center',
              gap: '12px',
              padding: '12px',
              borderRadius: '8px',
              cursor: 'pointer',
              backgroundColor: 'transparent',
              transition: 'background-color 0.2s'
            }}
            onMouseEnter={(e) => e.currentTarget.style.backgroundColor = 'rgba(11, 20, 38, 0.5)'}
            onMouseLeave={(e) => e.currentTarget.style.backgroundColor = 'transparent'}
            >
              <input
                type="checkbox"
                checked={isAllStatusesSelected}
                onChange={() => onStatusToggle('all')}
                style={{
                  width: '16px',
                  height: '16px',
                  accentColor: '#00BFFF',
                  cursor: 'pointer'
                }}
              />
              <span style={{
                color: '#FFFFFF',
                fontWeight: '500',
                fontSize: '14px'
              }}>
                All Statuses
              </span>
            </label>
          </div>

          {/* Individual Statuses */}
          {HEALTH_STATUSES.map((status) => {
            const isChecked = selectedStatuses.includes(status.value);

            return (
              <div key={status.value} style={{ width: '100%' }}>
                <label style={{
                  display: 'flex',
                  alignItems: 'center',
                  gap: '12px',
                  padding: '12px',
                  borderRadius: '8px',
                  cursor: 'pointer',
                  backgroundColor: 'transparent',
                  transition: 'background-color 0.2s'
                }}
                onMouseEnter={(e) => e.currentTarget.style.backgroundColor = 'rgba(11, 20, 38, 0.5)'}
                onMouseLeave={(e) => e.currentTarget.style.backgroundColor = 'transparent'}
                >
                  <input
                    type="checkbox"
                    checked={isChecked}
                    onChange={() => onStatusToggle(status.value)}
                    style={{
                      width: '16px',
                      height: '16px',
                      accentColor: '#00BFFF',
                      cursor: 'pointer'
                    }}
                  />
                  <div className={`w-3 h-3 rounded-full`} style={{
                    backgroundColor: status.value === 'healthy' ? '#10B981' :
                                   status.value === 'degraded' ? '#F59E0B' :
                                   status.value === 'down' ? '#EF4444' : '#6B7280'
                  }} />
                  <span style={{
                    color: '#FFFFFF',
                    fontWeight: '500',
                    fontSize: '14px'
                  }}>
                    {status.label}
                  </span>
                </label>
              </div>
            );
          })}
        </div>
      </div>
    </div>
  );
};