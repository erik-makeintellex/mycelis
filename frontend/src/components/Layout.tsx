/**
 * MYCELIS Platform - Main Layout Component
 * Provides navigation and consistent layout structure
 */

import React from 'react';
import { Link, useLocation } from 'react-router-dom';
import { Activity, Home, FileText } from 'lucide-react';
import { SystemStatus } from './SystemStatus';
import { Logo } from './Logo';

interface LayoutProps {
  children: React.ReactNode;
}

export const Layout: React.FC<LayoutProps> = ({ children }) => {
  const location = useLocation();

  const navigation = [
    { name: 'Dashboard', href: '/', icon: Home },
    { name: 'Executive Brief', href: '/executive-brief', icon: FileText },
    { name: 'Health Monitor', href: '/health', icon: Activity },
  ];

  const isActiveRoute = (href: string) => {
    return location.pathname === href;
  };

  return (
    <div className="min-h-screen bg-gradient-to-br from-navy-deep to-navy-medium">
      {/* Header */}
      <header className="bg-navy-deep/80 backdrop-blur-md border-b border-blue-electric/20">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="flex justify-between items-center h-16">
            {/* Logo */}
            <div className="flex items-center space-x-4">
              <div className="flex items-center space-x-3">
                <Logo size="md" />
                <div>
                  <h1 className="text-xl font-bold text-primary">MYCELIS</h1>
                  <p className="text-xs text-secondary">AI Workforce Platform</p>
                </div>
              </div>
            </div>

            {/* Navigation */}
            <nav className="hidden md:flex space-x-8">
              {navigation.map((item) => {
                const Icon = item.icon;
                const isActive = isActiveRoute(item.href);
                
                return (
                  <Link
                    key={item.name}
                    to={item.href}
                    className={`flex items-center space-x-2 px-3 py-2 rounded-md text-sm font-medium transition-colors ${
                      isActive
                        ? 'text-blue-electric bg-blue-electric/10'
                        : 'text-secondary hover:text-primary hover:bg-white/5'
                    }`}
                  >
                    <Icon size={18} />
                    <span>{item.name}</span>
                  </Link>
                );
              })}
            </nav>

            {/* System Status */}
            <SystemStatus />
          </div>
        </div>
      </header>

      {/* Mobile Navigation */}
      <nav className="md:hidden bg-navy-deep/90 backdrop-blur-md border-b border-blue-electric/20">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="flex space-x-1 py-2">
            {navigation.map((item) => {
              const Icon = item.icon;
              const isActive = isActiveRoute(item.href);
              
              return (
                <Link
                  key={item.name}
                  to={item.href}
                  className={`flex-1 flex flex-col items-center space-y-1 px-3 py-2 rounded-md text-xs font-medium transition-colors ${
                    isActive
                      ? 'text-blue-electric bg-blue-electric/10'
                      : 'text-secondary hover:text-primary hover:bg-white/5'
                  }`}
                >
                  <Icon size={18} />
                  <span>{item.name}</span>
                </Link>
              );
            })}
          </div>
        </div>
      </nav>

      {/* Main Content */}
      <main className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
        {children}
      </main>

      {/* Footer */}
      <footer className="bg-navy-deep/60 backdrop-blur-md border-t border-blue-electric/20 mt-auto">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-4">
          <div className="flex justify-between items-center text-sm text-secondary">
            <div>
              <p>&copy; 2024 MYCELIS Platform. Security-first AI workforce.</p>
            </div>
            <div className="flex items-center space-x-4">
              <span>v0.1.0</span>
              <span>•</span>
              <span>Self-hosted</span>
            </div>
          </div>
        </div>
      </footer>
    </div>
  );
};