import React, { createContext, useContext } from 'react';

export type LicenseTier = 'community' | 'team' | 'business' | 'enterprise';

type AllowedCadence = 'daily' | 'hourly' | 'event' | 'weekly' | 'custom';

interface LicenseFeatureSet {
  tier: LicenseTier;
  createCustomAgents: boolean;
  manageConnectors: boolean;
  advancedAnalytics: boolean;
  crossWorkspaceOrchestration: boolean;
  allowedCadences: AllowedCadence[];
  maxActiveTeams: number | null;
}

const tierMatrix: Record<LicenseTier, LicenseFeatureSet> = {
  community: {
    tier: 'community',
    createCustomAgents: false,
    manageConnectors: false,
    advancedAnalytics: false,
    crossWorkspaceOrchestration: false,
    allowedCadences: ['daily', 'weekly'],
    maxActiveTeams: 3,
  },
  team: {
    tier: 'team',
    createCustomAgents: true,
    manageConnectors: true,
    advancedAnalytics: false,
    crossWorkspaceOrchestration: false,
    allowedCadences: ['daily', 'weekly', 'hourly', 'event'],
    maxActiveTeams: null,
  },
  business: {
    tier: 'business',
    createCustomAgents: true,
    manageConnectors: true,
    advancedAnalytics: true,
    crossWorkspaceOrchestration: true,
    allowedCadences: ['daily', 'weekly', 'hourly', 'event', 'custom'],
    maxActiveTeams: null,
  },
  enterprise: {
    tier: 'enterprise',
    createCustomAgents: true,
    manageConnectors: true,
    advancedAnalytics: true,
    crossWorkspaceOrchestration: true,
    allowedCadences: ['daily', 'weekly', 'hourly', 'event', 'custom'],
    maxActiveTeams: null,
  },
};

interface LicenseProviderProps {
  children: React.ReactNode;
}

const LicenseContext = createContext<LicenseFeatureSet>(tierMatrix.enterprise);

export const LicenseProvider: React.FC<LicenseProviderProps> = ({ children }) => {
  const envTier = (import.meta.env?.VITE_DEFAULT_LICENSE_TIER as LicenseTier | undefined)?.toLowerCase() as LicenseTier | undefined;
  const activeTier = envTier && tierMatrix[envTier] ? envTier : 'enterprise';
  return (
    <LicenseContext.Provider value={tierMatrix[activeTier]}>
      {children}
    </LicenseContext.Provider>
  );
};

export const useLicense = () => useContext(LicenseContext);

