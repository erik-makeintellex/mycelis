/**
 * TeamBuilderWorkflow - Comprehensive team building workflow state management
 *
 * Architecture: 7 interconnected contexts managing different aspects of team building:
 * 1. TeamContext - Basic team information (name, description, mission)
 * 2. StepContext - Wizard navigation and progress tracking
 * 3. WorkflowContext - Team workflow type and configuration
 * 4. AgentRoleContext - Agent assignment and role configuration
 * 5. DataFlowContext - Information flow between agents/teams
 * 6. ExecutiveContext - Executive brief integration settings
 * 7. ValidationContext - Real-time validation and error handling
 */

import React, { createContext, useContext, useState, useCallback, useEffect } from 'react';

// ============================================================================
// TYPE DEFINITIONS
// ============================================================================

export type WorkflowType = 'sequential' | 'parallel' | 'hub' | 'custom';

export interface TeamBasics {
  name: string;
  description: string;
  mission: string;
  maxSize: number;
}

export type CadenceOption = 'hourly' | 'daily' | 'weekly' | 'event' | 'custom';

export interface MissionCadence {
  mission: string;
  primaryOutcome: string;
  cadence: CadenceOption;
  customCron: string;
  startTime: string;
  timezone: string;
  stakeholders: string[];
  successMetrics: string[];
  cadenceNotes: string;
}


export interface LeadCharter {
  leadRole: string;
  responsibilities: string;
  reportingFormat: string;
  reportingCadence: string;
  escalationPath: string;
  communicationChannels: string[];
  deliveryArtifacts: string[];
  notes: string;
}
export interface WorkflowConfiguration {
  type: WorkflowType;
  description: string;
  outputMode: 'feed_sequential' | 'all_to_user' | 'hybrid';
  natsChannelPrefix: string;
}

export interface AgentRole {
  id: string;
  agentId: string;
  agentName: string;
  role: string;
  position: number;
  configuration: Record<string, any>;
  inputSources: string[];
  outputTargets: string[];
  mcpProfileId?: string;
}

export interface DataFlowConnection {
  from: string;
  to: string;
  dataType: string;
  transformations?: string[];
}

export interface ExecutiveIntegration {
  enabled: boolean;
  briefId?: string;
  priority: 'low' | 'medium' | 'high' | 'critical';
  reportingFrequency: 'realtime' | 'hourly' | 'daily' | 'on_completion';
  stakeholders: string[];
}

export interface ValidationError {
  field: string;
  message: string;
  severity: 'error' | 'warning' | 'info';
}

export type WizardStep = 'mission' | 'lead' | 'rhythm' | 'agents' | 'guidelines' | 'review';

const defaultMissionCadence: MissionCadence = {
  mission: '',
  primaryOutcome: '',
  cadence: 'daily',
  customCron: '',
  startTime: '09:00',
  timezone: Intl.DateTimeFormat().resolvedOptions().timeZone,
  stakeholders: [],
  successMetrics: [],
  cadenceNotes: '',
};

const defaultLeadCharter: LeadCharter = {
  leadRole: '',
  responsibilities: '',
  reportingFormat: '',
  reportingCadence: '',
  escalationPath: '',
  communicationChannels: [],
  deliveryArtifacts: [],
  notes: '',
};

// ============================================================================
// CONTEXT 1: TEAM CONTEXT
// ============================================================================

interface TeamContextValue {
  teamBasics: TeamBasics;
  missionCadence: MissionCadence;
  leadCharter: LeadCharter;
  updateTeamBasics: (updates: Partial<TeamBasics>) => void;
  updateMissionCadence: (updates: Partial<MissionCadence>) => void;
  updateLeadCharter: (updates: Partial<LeadCharter>) => void;
  resetTeam: () => void;
}

const TeamContext = createContext<TeamContextValue | null>(null);

export const useTeamContext = () => {
  const context = useContext(TeamContext);
  if (!context) {
    throw new Error('useTeamContext must be used within TeamBuilderWorkflowProvider');
  }
  return context;
};

// ============================================================================
// CONTEXT 2: STEP CONTEXT
// ============================================================================

interface StepContextValue {
  currentStep: WizardStep;
  completedSteps: Set<WizardStep>;
  canProceed: boolean;
  goToStep: (step: WizardStep) => void;
  nextStep: () => void;
  previousStep: () => void;
  markStepComplete: (step: WizardStep) => void;
  getStepProgress: () => number;
}

const StepContext = createContext<StepContextValue | null>(null);

export const useStepContext = () => {
  const context = useContext(StepContext);
  if (!context) {
    throw new Error('useStepContext must be used within TeamBuilderWorkflowProvider');
  }
  return context;
};

// ============================================================================
// CONTEXT 3: WORKFLOW CONTEXT
// ============================================================================

interface WorkflowContextValue {
  workflowConfig: WorkflowConfiguration;
  updateWorkflowConfig: (updates: Partial<WorkflowConfiguration>) => void;
  getWorkflowTemplate: (type: WorkflowType) => Partial<WorkflowConfiguration>;
  validateWorkflow: () => ValidationError[];
}

const WorkflowContext = createContext<WorkflowContextValue | null>(null);

export const useWorkflowContext = () => {
  const context = useContext(WorkflowContext);
  if (!context) {
    throw new Error('useWorkflowContext must be used within TeamBuilderWorkflowProvider');
  }
  return context;
};

// ============================================================================
// CONTEXT 4: AGENT ROLE CONTEXT
// ============================================================================

interface AgentRoleContextValue {
  agentRoles: AgentRole[];
  addAgentRole: (agentId: string, agentName: string) => void;
  removeAgentRole: (roleId: string) => void;
  updateAgentRole: (roleId: string, updates: Partial<AgentRole>) => void;
  updateAgentMCPProfile: (roleId: string, profileId: string | null) => void;
  reorderAgentRoles: (roleIds: string[]) => void;
  getAvailableRoles: () => string[];
  validateAgentConfiguration: () => ValidationError[];
}

const AgentRoleContext = createContext<AgentRoleContextValue | null>(null);

export const useAgentRoleContext = () => {
  const context = useContext(AgentRoleContext);
  if (!context) {
    throw new Error('useAgentRoleContext must be used within TeamBuilderWorkflowProvider');
  }
  return context;
};

// ============================================================================
// CONTEXT 5: DATA FLOW CONTEXT
// ============================================================================

interface DataFlowContextValue {
  dataFlowConfig: any;
  updateDataFlowConfig: (updates: any) => void;
  dataFlowConnections: DataFlowConnection[];
  addConnection: (connection: DataFlowConnection) => void;
  removeConnection: (from: string, to: string) => void;
  updateConnection: (from: string, to: string, updates: Partial<DataFlowConnection>) => void;
  getConnectionsForAgent: (agentId: string) => { incoming: DataFlowConnection[]; outgoing: DataFlowConnection[] };
  validateDataFlow: () => ValidationError[];
  generateNATSTopology: () => Record<string, string[]>;
}

const DataFlowContext = createContext<DataFlowContextValue | null>(null);

export const useDataFlowContext = () => {
  const context = useContext(DataFlowContext);
  if (!context) {
    throw new Error('useDataFlowContext must be used within TeamBuilderWorkflowProvider');
  }
  return context;
};

// ============================================================================
// CONTEXT 6: EXECUTIVE CONTEXT
// ============================================================================

interface ExecutiveContextValue {
  executiveIntegration: ExecutiveIntegration;
  executiveConfig: any;
  updateExecutiveIntegration: (updates: Partial<ExecutiveIntegration>) => void;
  updateExecutiveConfig: (updates: any) => void;
  getAvailableBriefs: () => Array<{ id: string; name: string; status: string }>;
  validateExecutiveIntegration: () => ValidationError[];
}

const ExecutiveContext = createContext<ExecutiveContextValue | null>(null);

export const useExecutiveContext = () => {
  const context = useContext(ExecutiveContext);
  if (!context) {
    throw new Error('useExecutiveContext must be used within TeamBuilderWorkflowProvider');
  }
  return context;
};

// ============================================================================
// CONTEXT 7: VALIDATION CONTEXT
// ============================================================================

interface ValidationContextValue {
  allErrors: ValidationError[];
  stepErrors: Record<WizardStep, ValidationError[]>;
  isStepValid: (step: WizardStep) => boolean;
  isTeamValid: () => boolean;
  validateCurrentStep: () => ValidationError[];
  validateAllSteps: () => Record<WizardStep, ValidationError[]>;
  clearErrors: (step?: WizardStep) => void;
}

const ValidationContext = createContext<ValidationContextValue | null>(null);

export const useValidationContext = () => {
  const context = useContext(ValidationContext);
  if (!context) {
    throw new Error('useValidationContext must be used within TeamBuilderWorkflowProvider');
  }
  return context;
};

// ============================================================================
// MASTER PROVIDER COMPONENT
// ============================================================================

interface TeamBuilderWorkflowProviderProps {
  children: React.ReactNode;
  initialTeam?: Partial<TeamBasics>;
}

export const TeamBuilderWorkflowProvider: React.FC<TeamBuilderWorkflowProviderProps> = ({
  children,
  initialTeam = {},
}) => {
  // ============================================================================
  // SHARED STATE
  // ============================================================================

  const [teamBasics, setTeamBasics] = useState<TeamBasics>({
    name: '',
    description: '',
    mission: '',
    maxSize: 5,
    ...initialTeam
  });

  const [missionCadence, setMissionCadence] = useState<MissionCadence>(() => ({ ...defaultMissionCadence }));
  const [leadCharter, setLeadCharter] = useState<LeadCharter>(() => ({ ...defaultLeadCharter }));

  const [currentStep, setCurrentStep] = useState<WizardStep>('mission');
  const [completedSteps, setCompletedSteps] = useState<Set<WizardStep>>(new Set());

  const [workflowConfig, setWorkflowConfig] = useState<WorkflowConfiguration>({
    type: 'sequential',
    description: '',
    outputMode: 'all_to_user',
    natsChannelPrefix: ''
  });

  const [agentRoles, setAgentRoles] = useState<AgentRole[]>([]);
  const [dataFlowConnections, setDataFlowConnections] = useState<DataFlowConnection[]>([]);

  const [executiveIntegration, setExecutiveIntegration] = useState<ExecutiveIntegration>({
    enabled: false,
    priority: 'medium',
    reportingFrequency: 'on_completion',
    stakeholders: []
  });

  const [executiveConfig, setExecutiveConfig] = useState<any>({});

  const [allErrors, setAllErrors] = useState<ValidationError[]>([]);
  const [stepErrors, setStepErrors] = useState<Record<WizardStep, ValidationError[]>>({
    mission: [],
    lead: [],
    rhythm: [],
    agents: [],
    guidelines: [],
    review: []
  });

  useEffect(() => {
    if (teamBasics.mission && !missionCadence.mission) {
      setMissionCadence(prev => ({ ...prev, mission: teamBasics.mission }));
    }
  }, [teamBasics.mission, missionCadence.mission]);


  // ============================================================================
  // STEP CONTEXT IMPLEMENTATION
  // ============================================================================

  const stepOrder: WizardStep[] = ['mission', 'lead', 'rhythm', 'agents', 'guidelines', 'review'];

  const goToStep = useCallback((step: WizardStep) => {
    setCurrentStep(step);
  }, []);

  const nextStep = useCallback(() => {
    const currentIndex = stepOrder.indexOf(currentStep);
    if (currentIndex < stepOrder.length - 1) {
      setCurrentStep(stepOrder[currentIndex + 1]);
    }
  }, [currentStep]);

  const previousStep = useCallback(() => {
    const currentIndex = stepOrder.indexOf(currentStep);
    if (currentIndex > 0) {
      setCurrentStep(stepOrder[currentIndex - 1]);
    }
  }, [currentStep]);

  const markStepComplete = useCallback((step: WizardStep) => {
    setCompletedSteps(prev => new Set([...prev, step]));
  }, []);

  const getStepProgress = useCallback(() => {
    return (completedSteps.size / stepOrder.length) * 100;
  }, [completedSteps.size]);

  // ============================================================================
  // WORKFLOW CONTEXT IMPLEMENTATION
  // ============================================================================

  const updateWorkflowConfig = useCallback((updates: Partial<WorkflowConfiguration>) => {
    setWorkflowConfig(prev => ({ ...prev, ...updates }));
  }, []);

  const getWorkflowTemplate = useCallback((type: WorkflowType): Partial<WorkflowConfiguration> => {
    const templates = {
      sequential: {
        description: 'Agents work in sequence, passing outputs to the next agent',
        outputMode: 'feed_sequential' as const,
        natsChannelPrefix: 'seq'
      },
      parallel: {
        description: 'All agents work simultaneously on different aspects',
        outputMode: 'all_to_user' as const,
        natsChannelPrefix: 'par'
      },
      hub: {
        description: 'One central agent coordinates with multiple specialists',
        outputMode: 'hybrid' as const,
        natsChannelPrefix: 'hub'
      },
      custom: {
        description: 'Custom workflow with user-defined connections',
        outputMode: 'hybrid' as const,
        natsChannelPrefix: 'custom'
      }
    };
    return templates[type];
  }, []);

  // ============================================================================
  // VALIDATION CONTEXT IMPLEMENTATION
  // ============================================================================

  const validateCurrentStep = useCallback((): ValidationError[] => {
    const errors: ValidationError[] = [];

    switch (currentStep) {
      case 'mission':
        if (!teamBasics.name.trim()) {
          errors.push({ field: 'name', message: 'Team name is required', severity: 'error' });
        }
        if (!missionCadence.mission.trim()) {
          errors.push({ field: 'mission', message: 'Team mission is required', severity: 'error' });
        }
        if (missionCadence.cadence === 'custom' && !missionCadence.customCron.trim()) {
          errors.push({ field: 'customCron', message: 'Provide a cron expression for custom cadence', severity: 'error' });
        }
        break;

      case 'lead':
        if (!leadCharter.responsibilities.trim()) {
          errors.push({ field: 'responsibilities', message: 'Summarize the lead responsibilities', severity: 'error' });
        }
        if (!leadCharter.reportingFormat.trim()) {
          errors.push({ field: 'reportingFormat', message: 'Select a reporting format', severity: 'error' });
        }
        if (!leadCharter.escalationPath.trim()) {
          errors.push({ field: 'escalationPath', message: 'Define the escalation path', severity: 'error' });
        }
        break;

      case 'rhythm':
        if (!workflowConfig.type) {
          errors.push({ field: 'type', message: 'Workflow type is required', severity: 'error' });
        }
        break;

      case 'agents':
        if (agentRoles.length === 0) {
          errors.push({ field: 'agents', message: 'At least one agent is required', severity: 'error' });
        }
        if (agentRoles.length > teamBasics.maxSize) {
          errors.push({ field: 'agents', message: `Too many agents (max: ${teamBasics.maxSize})`, severity: 'error' });
        }
        break;

      case 'guidelines':
        // Validation for user guardrails will be added in future iteration
        break;

      case 'review':
        // Final validation handled before launch submission
        break;
    }

    setStepErrors(prev => ({ ...prev, [currentStep]: errors }));
    return errors;
  }, [currentStep, teamBasics, missionCadence, workflowConfig, agentRoles, executiveIntegration, leadCharter]);

  const isStepValid = useCallback((step: WizardStep) => {
    return stepErrors[step].length === 0;
  }, [stepErrors]);

  const isTeamValid = useCallback(() => {
    return Object.values(stepErrors).every(errors => errors.length === 0);
  }, [stepErrors]);

  // Auto-validate current step when data changes
  useEffect(() => {
    validateCurrentStep();
  }, [validateCurrentStep]);

  // Determine if can proceed
  const canProceed = isStepValid(currentStep);

  // ============================================================================
  // CONTEXT VALUE OBJECTS
  // ============================================================================

  const teamContextValue: TeamContextValue = {
    teamBasics,
    missionCadence,
    leadCharter,
    updateTeamBasics: (updates) => setTeamBasics(prev => ({ ...prev, ...updates })),
    updateMissionCadence: (updates) => setMissionCadence(prev => ({ ...prev, ...updates })),
    updateLeadCharter: (updates) => setLeadCharter(prev => ({ ...prev, ...updates })),
    resetTeam: () => {
      setTeamBasics({ name: '', description: '', mission: '', maxSize: 5 });
      setMissionCadence({ ...defaultMissionCadence });
      setLeadCharter({ ...defaultLeadCharter });
    }
  };

  const stepContextValue: StepContextValue = {
    currentStep,
    completedSteps,
    canProceed,
    goToStep,
    nextStep,
    previousStep,
    markStepComplete,
    getStepProgress
  };

  const workflowContextValue: WorkflowContextValue = {
    workflowConfig,
    updateWorkflowConfig,
    getWorkflowTemplate,
    validateWorkflow: () => [] // TODO: Implement
  };

  const agentRoleContextValue: AgentRoleContextValue = {
    agentRoles,
    addAgentRole: (agentId, agentName) => {
      const newRole: AgentRole = {
        id: `role_${Date.now()}`,
        agentId,
        agentName,
        role: 'worker',
        position: agentRoles.length,
        configuration: {},
        inputSources: [],
        outputTargets: [],
        mcpProfileId: undefined
      };
      setAgentRoles(prev => [...prev, newRole]);
    },
    removeAgentRole: (roleId) => setAgentRoles(prev => prev.filter(role => role.id !== roleId)),
    updateAgentRole: (roleId, updates) => setAgentRoles(prev =>
      prev.map(role => role.id === roleId ? { ...role, ...updates } : role)
    ),
    updateAgentMCPProfile: (roleId, profileId) => setAgentRoles(prev =>
      prev.map(role =>
        role.id === roleId
          ? { ...role, mcpProfileId: profileId ?? undefined }
          : role
      )
    ),
    reorderAgentRoles: (roleIds) => {
      const reordered = roleIds.map(id => agentRoles.find(role => role.id === id)!).filter(Boolean);
      setAgentRoles(reordered);
    },
    getAvailableRoles: () => ['worker', 'coordinator', 'reviewer', 'specialist'],
    validateAgentConfiguration: () => [] // TODO: Implement
  };

  const dataFlowContextValue: DataFlowContextValue = {
    dataFlowConfig: {},
    updateDataFlowConfig: () => {},
    dataFlowConnections,
    addConnection: (connection) => setDataFlowConnections(prev => [...prev, connection]),
    removeConnection: (from, to) => setDataFlowConnections(prev =>
      prev.filter(conn => !(conn.from === from && conn.to === to))
    ),
    updateConnection: (from, to, updates) => setDataFlowConnections(prev =>
      prev.map(conn =>
        conn.from === from && conn.to === to ? { ...conn, ...updates } : conn
      )
    ),
    getConnectionsForAgent: (agentId) => ({
      incoming: dataFlowConnections.filter(conn => conn.to === agentId),
      outgoing: dataFlowConnections.filter(conn => conn.from === agentId)
    }),
    validateDataFlow: () => [], // TODO: Implement
    generateNATSTopology: () => ({}) // TODO: Implement
  };

  const executiveContextValue: ExecutiveContextValue = {
    executiveIntegration,
    executiveConfig,
    updateExecutiveIntegration: (updates) => setExecutiveIntegration(prev => ({ ...prev, ...updates })),
    updateExecutiveConfig: (updates) => setExecutiveConfig((prev: any) => ({ ...prev, ...updates })),
    getAvailableBriefs: () => [], // TODO: Implement API call
    validateExecutiveIntegration: () => [] // TODO: Implement
  };

  const validationContextValue: ValidationContextValue = {
    allErrors,
    stepErrors,
    isStepValid,
    isTeamValid,
    validateCurrentStep,
    validateAllSteps: () => stepErrors, // TODO: Implement
    clearErrors: (step) => {
      if (step) {
        setStepErrors(prev => ({ ...prev, [step]: [] }));
      } else {
        setStepErrors({
          mission: [],
          lead: [],
          rhythm: [],
          agents: [],
          guidelines: [],
          review: []
        });
        setAllErrors([]);
      }
    }
  };

  // ============================================================================
  // NESTED PROVIDER STRUCTURE
  // ============================================================================

  return (
    <TeamContext.Provider value={teamContextValue}>
      <StepContext.Provider value={stepContextValue}>
        <WorkflowContext.Provider value={workflowContextValue}>
          <AgentRoleContext.Provider value={agentRoleContextValue}>
            <DataFlowContext.Provider value={dataFlowContextValue}>
              <ExecutiveContext.Provider value={executiveContextValue}>
                <ValidationContext.Provider value={validationContextValue}>
                  {children}
                </ValidationContext.Provider>
              </ExecutiveContext.Provider>
            </DataFlowContext.Provider>
          </AgentRoleContext.Provider>
        </WorkflowContext.Provider>
      </StepContext.Provider>
    </TeamContext.Provider>
  );
};
