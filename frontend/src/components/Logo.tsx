/**
 * MYCELIS Platform Logo Component
 * Professional logo design with MakeIntellex branding
 */

import React from 'react';

interface LogoProps {
  size?: 'sm' | 'md' | 'lg';
  className?: string;
}

export const Logo: React.FC<LogoProps> = ({ size = 'md', className = '' }) => {
  const dimensions = {
    sm: 'w-6 h-6',
    md: 'w-8 h-8', 
    lg: 'w-12 h-12',
  };

  return (
    <div className={`${dimensions[size]} ${className} relative flex items-center justify-center bg-gradient-to-br from-blue-electric to-blue-nexus rounded-lg shadow-lg overflow-hidden`}>
      {/* Main Logo Design - Stylized "MY" with circuit pattern */}
      <div className="absolute inset-0 bg-gradient-to-br from-blue-electric/90 to-blue-nexus/90" />
      
      {/* Circuit pattern background */}
      <div className="absolute inset-0 opacity-20">
        <svg viewBox="0 0 32 32" className="w-full h-full">
          <defs>
            <pattern id="circuit" x="0" y="0" width="8" height="8" patternUnits="userSpaceOnUse">
              <path d="M2,2 L6,2 M2,6 L6,6 M4,0 L4,8" stroke="white" strokeWidth="0.5" fill="none" opacity="0.3"/>
            </pattern>
          </defs>
          <rect width="32" height="32" fill="url(#circuit)" />
        </svg>
      </div>
      
      {/* Main "MY" text */}
      <div className="relative z-10 flex items-center justify-center">
        <span className="text-white font-bold text-xs tracking-tight">
          MY
        </span>
      </div>
      
      {/* Subtle glow effect */}
      <div className="absolute inset-0 bg-white/10 rounded-lg animate-pulse" style={{ animationDuration: '3s' }} />
    </div>
  );
};