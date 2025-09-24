import axios from 'axios';

const API_BASE_URL = (import.meta.env?.VITE_API_URL as string) || 'http://localhost:8000';
const API_VERSION = '/api/v1';

export interface MetaAgentMission {
  mission: string;
  primary_outcome?: string;
  cadence: string;
  success_metrics: string[];
  stakeholders: string[];
}

export interface MetaAgentLeadCharter {
  lead_role?: string;
  responsibilities?: string;
  reporting_format?: string;
  reporting_cadence?: string;
  escalation_path?: string;
  communication_channels: string[];
}

export interface MetaAgentRhythm {
  workflow_template: string;
  trigger_type: string;
  nats_channel_prefix: string;
  routing_hint?: string;
  readiness_notes?: string;
  handoff_notes?: string;
}

export interface MetaAgentGuardrails {
  user_rules: string[];
  compliance_notes?: string;
}

export interface MetaAgentTeamContext {
  team_id: string;
  nats_subject?: string;
  user_prompt?: string;
}

export interface MetaAgentGenerationRequest {
  mission: MetaAgentMission;
  lead_charter: MetaAgentLeadCharter;
  rhythm: MetaAgentRhythm;
  guardrails?: MetaAgentGuardrails;
  max_personas?: number;
  team_context: MetaAgentTeamContext;
}

export interface MetaAgentPersona {
  draft_id: string;
  name: string;
  summary: string;
  responsibilities: string[];
  handoff_notes: string;
  recommended_tools: string[];
  default_provider: string;
  default_model: string;
  guardrail_emphasis: string[];
  category: string;
  confidence: number;
  input_expectations: string[];
  output_expectations: string[];
  rejection_criteria: string[];
  security_requirements: string[];
}

export interface MetaAgentWorkflowRecommendation {
  subject: string;
  description: string;
}

export interface MetaAgentSafetyNotice {
  level: 'info' | 'warning' | 'critical';
  message: string;
}

export interface MetaAgentGenerationResponse {
  generation_id: string;
  created_at: string;
  personas: MetaAgentPersona[];
  workflow_recommendations: MetaAgentWorkflowRecommendation[];
  safety_notices: MetaAgentSafetyNotice[];
  team_context: MetaAgentTeamContext;
}

const client = axios.create({
  baseURL: `${API_BASE_URL}${API_VERSION}`,
  timeout: 30000,
  headers: { 'Content-Type': 'application/json' }
});

client.interceptors.request.use(
  (config) => {
    const correlationId = crypto.randomUUID();
    config.headers['x-correlation-id'] = correlationId;
    return config;
  },
  (error) => Promise.reject(error)
);

client.interceptors.response.use(
  (response) => response,
  (error) => {
    console.error('[Meta Agents API Error]', {
      status: error.response?.status,
      data: error.response?.data,
    });
    return Promise.reject(error);
  }
);

export const metaAgentsApi = {
  async generate(request: MetaAgentGenerationRequest): Promise<MetaAgentGenerationResponse> {
    const response = await client.post<MetaAgentGenerationResponse>(
      '/meta/agents/generate',
      request
    );
    return response.data;
  }
};

export default metaAgentsApi;
