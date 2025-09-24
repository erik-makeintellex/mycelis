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
import type { MetaAgentPersona, MetaAgentWorkflowRecommendation, MetaAgentSafetyNotice, MetaAgentGenerationResponse } from '../services/metaAgentsApi';

// ============================================================================
// TYPE DEFINITIONS
// ============================================================================

export type WorkflowTemplate = 'relay' | 'pods' | 'hub' | 'custom';
export type WorkflowType = WorkflowTemplate;

export type TriggerType = 'cron' | 'event' | 'manual';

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

export interface MetaAgentLogEntry {
  id: string;
  timestamp: number;
  level: 'info' | 'success' | 'warning' | 'error';
  message: string;
}

export const WORKFLOW_TEMPLATE_PRESETS: Record<WorkflowTemplate, {
  description: string;
  outputMode: 'feed_sequential' | 'all_to_user' | 'hybrid';
  natsChannelPrefix: string;
  routingHint: string;
  defaultHandoff: string;
  defaultReadiness: string;
}> = {
  relay: {
    description: 'Agents collaborate in a baton-pass sequence where each step builds on the previous output.',
    outputMode: 'feed_sequential',
    natsChannelPrefix: 'relay',
    routingHint: 'Ideal for chained analysis → synthesis → review flows. Subjects follow mycelis.teams.relay.*.',
    defaultHandoff: 'Document baton-pass expectations between each agent (inputs required, formatting, review gates).',
    defaultReadiness: 'Confirm upstream artifacts are versioned and each agent knows their acceptance criteria.'
  },
  pods: {
    description: 'Multiple pods work in parallel on focused tasks before the lead aggregates final outputs.',
    outputMode: 'all_to_user',
    natsChannelPrefix: 'pods',
    routingHint: 'Great for pod-based research sprints. Subjects follow mycelis.teams.pods.[pod-name].*.',
    defaultHandoff: 'Note how pods synchronize (shared drive, status check-ins, lead integration cues).',
    defaultReadiness: 'Ensure each pod knows the lead’s aggregation window and data-sharing conventions.'
  },
  hub: {
    description: 'A central coordinator hub routes work to specialists and reconciles their responses.',
    outputMode: 'hybrid',
    natsChannelPrefix: 'hub',
    routingHint: 'Use for coordinator-led guardrails. Subjects follow mycelis.teams.hub.[role].*.',
    defaultHandoff: 'Describe hub responsibilities, routing rules, and escalation triggers back to operators.',
    defaultReadiness: 'Hub must have observability into every spoke; capture required dashboards or trackers.'
  },
  custom: {
    description: 'Design a bespoke coordination model. Meta agents will honor explicit connections you define later.',
    outputMode: 'hybrid',
    natsChannelPrefix: 'custom',
    routingHint: 'Perfect for advanced orchestrations. Use descriptive prefixes like mycelis.teams.custom.<mission>.',
    defaultHandoff: 'Spell out routing instructions so the meta agent can compile the topology safely.',
    defaultReadiness: 'List integration checks or manual approvals required before each run begins.'
  }
};
export interface WorkflowConfiguration {
  workflowTemplate: WorkflowTemplate;
  type: WorkflowTemplate;
  description: string;
  outputMode: 'feed_sequential' | 'all_to_user' | 'hybrid';
  natsChannelPrefix: string;
  routingHint: string;
  triggerType: TriggerType;
  cronExpression: string;
  eventTrigger: string;
  manualTriggerNotes: string;
  readinessNotes: string;
  handoffNotes: string;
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
  metaAgentGenerationId: string | null;
  metaAgentDrafts: MetaAgentPersona[];
  metaAgentRecommendations: MetaAgentWorkflowRecommendation[];
  metaAgentSafetyNotices: MetaAgentSafetyNotice[];
  metaAgentLogs: MetaAgentLogEntry[];
  updateTeamBasics: (updates: Partial<TeamBasics>) => void;
  updateMissionCadence: (updates: Partial<MissionCadence>) => void;
  updateLeadCharter: (updates: Partial<LeadCharter>) => void;
  updateMetaAgentDrafts: (response: MetaAgentGenerationResponse) => void;
  clearMetaAgentDrafts: () => void;
  appendMetaAgentLog: (entry: Omit<MetaAgentLogEntry, 'id' | 'timestamp'> & Partial<Pick<MetaAgentLogEntry, 'id' | 'timestamp'>>) => void;
  clearMetaAgentLogs: () => void;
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
  const [metaAgentGenerationId, setMetaAgentGenerationId] = useState<string | null>(null);
  const [metaAgentDrafts, setMetaAgentDrafts] = useState<MetaAgentPersona[]>([]);
  const [metaAgentRecommendations, setMetaAgentRecommendations] = useState<MetaAgentWorkflowRecommendation[]>([]);
  const [metaAgentSafetyNotices, setMetaAgentSafetyNotices] = useState<MetaAgentSafetyNotice[]>([]);
  const [metaAgentLogs, setMetaAgentLogs] = useState<MetaAgentLogEntry[]>([]);

  const [currentStep, setCurrentStep] = useState<WizardStep>('mission');
  const [completedSteps, setCompletedSteps] = useState<Set<WizardStep>>(new Set());

  const [workflowConfig, setWorkflowConfig] = useState<WorkflowConfiguration>({
    workflowTemplate: 'relay',
    type: 'relay',
    description: WORKFLOW_TEMPLATE_PRESETS.relay.description,
    outputMode: WORKFLOW_TEMPLATE_PRESETS.relay.outputMode,
    natsChannelPrefix: WORKFLOW_TEMPLATE_PRESETS.relay.natsChannelPrefix,
    routingHint: WORKFLOW_TEMPLATE_PRESETS.relay.routingHint,
    triggerType: 'cron',
    cronExpression: '',
    eventTrigger: '',
    manualTriggerNotes: '',
    readinessNotes: WORKFLOW_TEMPLATE_PRESETS.relay.defaultReadiness,
    handoffNotes: WORKFLOW_TEMPLATE_PRESETS.relay.defaultHandoff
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
    setWorkflowConfig(prev => {
      const nextTemplate = updates.workflowTemplate ?? updates.type ?? prev.workflowTemplate;
      const templateChanged = nextTemplate !== prev.workflowTemplate;
      const templateDefaults = WORKFLOW_TEMPLATE_PRESETS[nextTemplate];
      const previousDefaults = WORKFLOW_TEMPLATE_PRESETS[prev.workflowTemplate];

      const shouldAdoptNewPrefix = templateChanged && (!prev.natsChannelPrefix || prev.natsChannelPrefix === previousDefaults.natsChannelPrefix);

      return {
        ...prev,
        ...updates,
        workflowTemplate: nextTemplate,
        type: nextTemplate,
        description: updates.description ?? (templateChanged ? templateDefaults.description : prev.description),
        outputMode: updates.outputMode ?? (templateChanged ? templateDefaults.outputMode : prev.outputMode),
        natsChannelPrefix: updates.natsChannelPrefix ?? (shouldAdoptNewPrefix ? templateDefaults.natsChannelPrefix : prev.natsChannelPrefix),
        routingHint: updates.routingHint ?? (templateChanged ? templateDefaults.routingHint : prev.routingHint),
        readinessNotes: updates.readinessNotes ?? (templateChanged ? templateDefaults.defaultReadiness : prev.readinessNotes),
        handoffNotes: updates.handoffNotes ?? (templateChanged ? templateDefaults.defaultHandoff : prev.handoffNotes),
        triggerType: updates.triggerType ?? prev.triggerType,
        cronExpression: updates.cronExpression ?? prev.cronExpression,
        eventTrigger: updates.eventTrigger ?? prev.eventTrigger,
        manualTriggerNotes: updates.manualTriggerNotes ?? prev.manualTriggerNotes
      };
    });
  }, []);

  const getWorkflowTemplate = useCallback((type: WorkflowType): Partial<WorkflowConfiguration> => {
    const template = WORKFLOW_TEMPLATE_PRESETS[type];
    return {
      workflowTemplate: type,
      type,
      description: template.description,
      outputMode: template.outputMode,
      natsChannelPrefix: template.natsChannelPrefix,
      routingHint: template.routingHint,
      readinessNotes: template.defaultReadiness,
      handoffNotes: template.defaultHandoff
    };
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
          errors.push({ field: 'workflowTemplate', message: 'Select an operating template', severity: 'error' });
        }
        if (!workflowConfig.natsChannelPrefix.trim()) {
          errors.push({ field: 'natsChannelPrefix', message: 'Provide a NATS channel prefix', severity: 'error' });
        }
        if (!workflowConfig.triggerType) {
          errors.push({ field: 'triggerType', message: 'Choose how this team is triggered', severity: 'error' });
        }
        if (workflowConfig.triggerType === 'cron' && !workflowConfig.cronExpression.trim()) {
          errors.push({ field: 'cronExpression', message: 'Add a cron expression or cadence note', severity: 'error' });
        }
        if (workflowConfig.triggerType === 'event' && !workflowConfig.eventTrigger.trim()) {
          errors.push({ field: 'eventTrigger', message: 'Describe the event signal that kicks off this team', severity: 'error' });
        }
        if (workflowConfig.triggerType === 'manual' && !workflowConfig.manualTriggerNotes.trim()) {
          errors.push({ field: 'manualTriggerNotes', message: 'Capture when operators manually start the team', severity: 'error' });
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
    metaAgentGenerationId,
    metaAgentDrafts,
    metaAgentRecommendations,
    metaAgentSafetyNotices,
    metaAgentLogs,
    updateTeamBasics: (updates) => setTeamBasics(prev => ({ ...prev, ...updates })),
    updateMissionCadence: (updates) => setMissionCadence(prev => ({ ...prev, ...updates })),
    updateLeadCharter: (updates) => setLeadCharter(prev => ({ ...prev, ...updates })),
    updateMetaAgentDrafts: (response) => {
      setMetaAgentGenerationId(response.generation_id);
      setMetaAgentDrafts(response.personas);
      setMetaAgentRecommendations(response.workflow_recommendations ?? []);
      setMetaAgentSafetyNotices(response.safety_notices ?? []);
      setMetaAgentLogs(prev => [
        {
          id: `log_${Date.now()}`,
          timestamp: Date.now(),
          level: 'success',
          message: `Generated ${response.personas.length} personas (generation ${response.generation_id}).`
        },
        ...prev
      ]);
    },
    clearMetaAgentDrafts: () => {
      setMetaAgentGenerationId(null);
      setMetaAgentDrafts([]);
      setMetaAgentRecommendations([]);
      setMetaAgentSafetyNotices([]);
    },
    appendMetaAgentLog: (entry) => {
      setMetaAgentLogs(prev => [
        {
          id: entry.id ?? `log_${Date.now()}`,
          timestamp: entry.timestamp ?? Date.now(),
          level: entry.level,
          message: entry.message
        },
        ...prev
      ]);
    },
    clearMetaAgentLogs: () => setMetaAgentLogs([]),
    resetTeam: () => {
      setTeamBasics({ name: '', description: '', mission: '', maxSize: 5 });
      setMissionCadence({ ...defaultMissionCadence });
      setLeadCharter({ ...defaultLeadCharter });
      setMetaAgentGenerationId(null);
      setMetaAgentDrafts([]);
      setMetaAgentRecommendations([]);
      setMetaAgentSafetyNotices([]);
      setMetaAgentLogs([]);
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
