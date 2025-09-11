/**
 * System Status Component
 * Real-time health monitoring indicator in the header
 */

import React from 'react';
import { CheckCircle, AlertTriangle, XCircle, Loader2 } from 'lucide-react';
import { useSystemStatus } from '../hooks/useApi';

export const SystemStatus: React.FC = () => {
  const { isLoading, isError, isHealthy, components } = useSystemStatus();

  if (isLoading) {
    return (
      <div className="flex items-center space-x-2 text-secondary">
        <Loader2 size={16} className="animate-spin" />
        <span className="text-sm">Checking system...</span>
      </div>
    );
  }

  if (isError) {
    return (
      <div className="flex items-center space-x-2 text-red-400">
        <XCircle size={16} />
        <span className="text-sm">System unavailable</span>
      </div>
    );
  }

  const healthyCount = components.filter((c: any) => c.status === 'healthy').length;
  const totalCount = components.length;
  
  if (isHealthy) {
    return (
      <div className="flex items-center space-x-2 text-green-400">
        <CheckCircle size={16} />
        <span className="text-sm">All systems operational</span>
        <span className="text-xs text-secondary">({healthyCount}/{totalCount})</span>
      </div>
    );
  }

  const degradedCount = components.filter((c: any) => c.status === 'degraded').length;
  const unhealthyCount = components.filter((c: any) => c.status === 'unhealthy' || c.status === 'unavailable').length;

  if (unhealthyCount > 0) {
    return (
      <div className="flex items-center space-x-2 text-red-400">
        <XCircle size={16} />
        <span className="text-sm">{unhealthyCount} service{unhealthyCount !== 1 ? 's' : ''} down</span>
      </div>
    );
  }

  if (degradedCount > 0) {
    return (
      <div className="flex items-center space-x-2 text-yellow-400">
        <AlertTriangle size={16} />
        <span className="text-sm">{degradedCount} service{degradedCount !== 1 ? 's' : ''} degraded</span>
      </div>
    );
  }

  return (
    <div className="flex items-center space-x-2 text-green-400">
      <CheckCircle size={16} />
      <span className="text-sm">Systems healthy</span>
    </div>
  );
};