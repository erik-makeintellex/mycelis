/**
 * Simple Dashboard - Debug Version
 * Minimal styling to ensure proper rendering
 */

import React from 'react';
import { Link } from 'react-router-dom';

export const SimpleDashboard: React.FC = () => {
  return (
    <div style={{ 
      padding: '2rem', 
      color: 'white', 
      background: 'linear-gradient(135deg, #0B1426 0%, #2D4A6B 100%)',
      minHeight: '100vh'
    }}>
      <div style={{ maxWidth: '1200px', margin: '0 auto' }}>
        {/* Header */}
        <div style={{ textAlign: 'center', marginBottom: '3rem' }}>
          <h1 style={{ fontSize: '3rem', marginBottom: '1rem', color: '#00BFFF' }}>
            MYCELIS Platform
          </h1>
          <p style={{ fontSize: '1.25rem', color: '#8FA8CC' }}>
            Self-hosted AI Workforce Platform
          </p>
        </div>

        {/* Status */}
        <div style={{ 
          display: 'flex', 
          justifyContent: 'center', 
          gap: '2rem', 
          marginBottom: '3rem',
          flexWrap: 'wrap'
        }}>
          <div style={{ display: 'flex', alignItems: 'center', gap: '0.5rem' }}>
            <div style={{ 
              width: '8px', 
              height: '8px', 
              backgroundColor: '#22c55e', 
              borderRadius: '50%',
              animation: 'pulse 2s infinite'
            }}></div>
            <span>System Operational</span>
          </div>
          <div style={{ display: 'flex', alignItems: 'center', gap: '0.5rem' }}>
            <span>⚡</span>
            <span>AI-Powered</span>
          </div>
        </div>

        {/* Cards */}
        <div style={{ 
          display: 'grid', 
          gridTemplateColumns: 'repeat(auto-fit, minmax(300px, 1fr))', 
          gap: '2rem',
          marginBottom: '3rem'
        }}>
          <div style={{ 
            background: 'rgba(26, 43, 71, 0.8)', 
            border: '1px solid rgba(0, 191, 255, 0.2)',
            borderRadius: '12px',
            padding: '2rem',
            textAlign: 'center'
          }}>
            <div style={{ 
              width: '64px', 
              height: '64px', 
              background: 'rgba(0, 191, 255, 0.2)',
              borderRadius: '16px',
              margin: '0 auto 1rem',
              display: 'flex',
              alignItems: 'center',
              justifyContent: 'center',
              fontSize: '24px'
            }}>
              🛡️
            </div>
            <h3 style={{ color: 'white', marginBottom: '0.5rem' }}>Security First</h3>
            <p style={{ color: '#8FA8CC', fontSize: '14px' }}>
              Local models and complete data sovereignty for enterprise security
            </p>
          </div>

          <div style={{ 
            background: 'rgba(26, 43, 71, 0.8)', 
            border: '1px solid rgba(0, 191, 255, 0.2)',
            borderRadius: '12px',
            padding: '2rem',
            textAlign: 'center'
          }}>
            <div style={{ 
              width: '64px', 
              height: '64px', 
              background: 'rgba(147, 51, 234, 0.2)',
              borderRadius: '16px',
              margin: '0 auto 1rem',
              display: 'flex',
              alignItems: 'center',
              justifyContent: 'center',
              fontSize: '24px'
            }}>
              ⚡
            </div>
            <h3 style={{ color: 'white', marginBottom: '0.5rem' }}>AI-Powered</h3>
            <p style={{ color: '#8FA8CC', fontSize: '14px' }}>
              Specialized AI teams that collaborate on complex business functions
            </p>
          </div>

          <div style={{ 
            background: 'rgba(26, 43, 71, 0.8)', 
            border: '1px solid rgba(0, 191, 255, 0.2)',
            borderRadius: '12px',
            padding: '2rem',
            textAlign: 'center'
          }}>
            <div style={{ 
              width: '64px', 
              height: '64px', 
              background: 'rgba(34, 197, 94, 0.2)',
              borderRadius: '16px',
              margin: '0 auto 1rem',
              display: 'flex',
              alignItems: 'center',
              justifyContent: 'center',
              fontSize: '24px'
            }}>
              🌐
            </div>
            <h3 style={{ color: 'white', marginBottom: '0.5rem' }}>Self-Hosted</h3>
            <p style={{ color: '#8FA8CC', fontSize: '14px' }}>
              Deploy anywhere with full control over your infrastructure
            </p>
          </div>
        </div>

        {/* Quick Actions */}
        <div style={{ 
          display: 'grid', 
          gridTemplateColumns: 'repeat(auto-fit, minmax(280px, 1fr))', 
          gap: '1.5rem'
        }}>
          <Link
            to="/executive-brief"
            style={{
              display: 'block',
              background: 'rgba(26, 43, 71, 0.8)',
              border: '1px solid rgba(0, 191, 255, 0.2)',
              borderRadius: '12px',
              padding: '2rem',
              textDecoration: 'none',
              color: 'inherit',
              transition: 'all 0.3s ease'
            }}
            onMouseOver={(e) => {
              e.currentTarget.style.borderColor = 'rgba(0, 191, 255, 0.5)';
            }}
            onMouseOut={(e) => {
              e.currentTarget.style.borderColor = 'rgba(0, 191, 255, 0.2)';
            }}
          >
            <div style={{ display: 'flex', alignItems: 'center', gap: '1rem' }}>
              <div style={{ fontSize: '32px' }}>📄</div>
              <div>
                <h3 style={{ color: 'white', margin: '0 0 0.5rem 0' }}>Executive Brief</h3>
                <p style={{ color: '#8FA8CC', margin: '0', fontSize: '14px' }}>
                  Generate comprehensive executive briefings with AI analysis
                </p>
              </div>
            </div>
          </Link>

          <Link
            to="/health"
            style={{
              display: 'block',
              background: 'rgba(26, 43, 71, 0.8)',
              border: '1px solid rgba(0, 191, 255, 0.2)',
              borderRadius: '12px',
              padding: '2rem',
              textDecoration: 'none',
              color: 'inherit',
              transition: 'all 0.3s ease'
            }}
            onMouseOver={(e) => {
              e.currentTarget.style.borderColor = 'rgba(0, 191, 255, 0.5)';
            }}
            onMouseOut={(e) => {
              e.currentTarget.style.borderColor = 'rgba(0, 191, 255, 0.2)';
            }}
          >
            <div style={{ display: 'flex', alignItems: 'center', gap: '1rem' }}>
              <div style={{ fontSize: '32px' }}>📊</div>
              <div>
                <h3 style={{ color: 'white', margin: '0 0 0.5rem 0' }}>Health Monitor</h3>
                <p style={{ color: '#8FA8CC', margin: '0', fontSize: '14px' }}>
                  Real-time monitoring of all system components and services
                </p>
              </div>
            </div>
          </Link>
        </div>
      </div>
    </div>
  );
};