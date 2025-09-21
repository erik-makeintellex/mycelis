/**
 * MYCELIS Platform - Professional Sidebar Component
 * Fixed 280px sidebar with logo, navigation, and system status footer
 */

import React from 'react';
import { Link, useLocation } from 'react-router-dom';
import { HomeIcon, DocumentTextIcon, ChartBarIcon, CogIcon, EyeIcon, BeakerIcon, LinkIcon, UserGroupIcon, ServerIcon } from '@heroicons/react/24/outline';
import { Logo } from './Logo';
import { useSystemStatus } from '../hooks/useApi';

export const Sidebar: React.FC = () => {
  const location = useLocation();
  const { isHealthy, isLoading } = useSystemStatus();

  const navigation = [
    { name: 'Dashboard', href: '/', icon: HomeIcon },
    { name: 'Executive Brief', href: '/executive-brief', icon: DocumentTextIcon },
    { name: 'Agent Personas', href: '/agent-personas', icon: CogIcon },
    { name: 'Backend Connections', href: '/backend-connections', icon: ServerIcon },
    { name: 'Team Composer', href: '/team-composer', icon: UserGroupIcon },
    { name: 'MCP Context Viewer', href: '/mcp-context', icon: EyeIcon },
    { name: 'Agent Validation', href: '/validation', icon: BeakerIcon },
    { name: 'Health Monitor', href: '/health', icon: ChartBarIcon },
    { name: 'Connected Services', href: '/settings/connected-services', icon: LinkIcon },
  ];

  const isActiveRoute = (href: string) => {
    return location.pathname === href;
  };

  return (
    <div 
      style={{ 
        height: '100%', 
        display: 'flex', 
        flexDirection: 'column',
        backgroundColor: '#0D1A2E' 
      }}
    >
      {/* Logo Section */}
      <div style={{ padding: '2.5rem' }}>
        <div style={{ display: 'flex', alignItems: 'center', gap: '0.75rem' }}>
          <Logo size="md" />
          <div>
            <h1 style={{ fontSize: '1.75rem', fontWeight: 'bold', color: 'white', margin: 0 }}>MYCELIS</h1>
          </div>
        </div>
      </div>

      {/* Navigation Links */}
      <nav style={{ flex: 1, paddingLeft: '1.5rem', paddingRight: '1.5rem' }}>
        <ul style={{ listStyle: 'none', padding: 0, margin: 0 }}>
          {navigation.map((item) => {
            const Icon = item.icon;
            const isActive = isActiveRoute(item.href);
            
            return (
              <li key={item.name} style={{ marginBottom: '0.5rem' }}>
                <Link
                  to={item.href}
                  style={{
                    display: 'flex',
                    alignItems: 'center',
                    gap: '0.75rem',
                    padding: '0.75rem 1rem',
                    borderRadius: '0.5rem',
                    fontSize: '1.125rem',
                    fontWeight: '500',
                    textDecoration: 'none',
                    color: isActive ? 'white' : '#d1d5db',
                    backgroundColor: isActive ? '#1A3A69' : 'transparent',
                    transition: 'all 0.2s'
                  }}
                >
                  <Icon className="w-4 h-4" style={{ width: '16px', height: '16px', minWidth: '16px', minHeight: '16px' }} />
                  <span>{item.name}</span>
                </Link>
              </li>
            );
          })}
        </ul>
      </nav>

      {/* System Status Footer */}
      <div style={{ padding: '1.5rem', borderTop: '1px solid #1A3A69' }}>
        <div style={{ display: 'flex', alignItems: 'center', gap: '0.75rem' }}>
          <div
            style={{
              width: '0.75rem',
              height: '0.75rem',
              borderRadius: '50%',
              backgroundColor: isLoading 
                ? '#fbbf24' 
                : isHealthy 
                  ? '#22c55e' 
                  : '#ef4444'
            }}
          />
          <span style={{ fontSize: '1.125rem', fontWeight: '500', color: '#d1d5db' }}>
            {isLoading 
              ? 'Checking System...' 
              : isHealthy 
                ? 'System Operational' 
                : 'System Failure'
            }
          </span>
        </div>
      </div>
    </div>
  );
};