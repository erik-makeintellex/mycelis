import React, { useEffect, useMemo, useRef, useState } from 'react';
import {
  Brain,
  RefreshCcw,
  ShieldCheck,
  Zap,
  ClipboardList,
  Plus,
  Users,
  AlertCircle
} from 'lucide-react';
import { useTeamContext, useWorkflowContext, useAgentRoleContext } from '../../../contexts/TeamBuilderWorkflow';
import { Button } from '../../ui/Button';
import metaAgentsApi, {
  type MetaAgentPersona
} from '../../../services/metaAgentsApi';

const mapPersonaCategoryToRole = (category: string): string => {
  const normalized = category.toLowerCase();
  if (normalized.includes('research')) return 'researcher';
  if (normalized.includes('content') || normalized.includes('writer')) return 'writer';
  if (normalized.includes('govern') || normalized.includes('review')) return 'reviewer';
  if (normalized.includes('coord')) return 'coordinator';
  return 'worker';
};

export const AgentBlueprintStep: React.FC = () => {
  const {
    teamBasics,
    missionCadence,
    leadCharter,
    metaAgentDrafts,
    metaAgentGenerationId,
    metaAgentRecommendations,
    metaAgentSafetyNotices,
    updateMetaAgentDrafts,
    clearMetaAgentDrafts,
    metaAgentLogs,
    appendMetaAgentLog
  } = useTeamContext();
  const { workflowConfig } = useWorkflowContext();
  const { agentRoles, addAgentRole, updateAgentRole } = useAgentRoleContext();
  const agentRolesRef = useRef(agentRoles);
  useEffect(() => {
    agentRolesRef.current = agentRoles;
  }, [agentRoles]);

  const [isGenerating, setIsGenerating] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const canGenerate = useMemo(() => {
    return Boolean(
      missionCadence.mission.trim() &&
      workflowConfig.workflowTemplate &&
      workflowConfig.natsChannelPrefix
    );
  }, [missionCadence.mission, workflowConfig.workflowTemplate, workflowConfig.natsChannelPrefix]);

  const buildRequestPayload = () => {
    const natsSubject = workflowConfig.natsChannelPrefix
      ? `mycelis.teams.${workflowConfig.natsChannelPrefix}`
      : undefined;
    const teamId = teamBasics.name || 'draft-team';
    const userPrompt = missionCadence.cadenceNotes || leadCharter.notes || missionCadence.mission;

    return {
      mission: {
        mission: missionCadence.mission,
        primary_outcome: missionCadence.primaryOutcome,
        cadence: missionCadence.cadence,
        success_metrics: missionCadence.successMetrics,
        stakeholders: missionCadence.stakeholders,
      },
      lead_charter: {
        lead_role: leadCharter.leadRole,
        responsibilities: leadCharter.responsibilities,
        reporting_format: leadCharter.reportingFormat,
        reporting_cadence: leadCharter.reportingCadence,
        escalation_path: leadCharter.escalationPath,
        communication_channels: leadCharter.communicationChannels,
      },
      rhythm: {
        workflow_template: workflowConfig.workflowTemplate,
        trigger_type: workflowConfig.triggerType,
        nats_channel_prefix: workflowConfig.natsChannelPrefix,
        routing_hint: workflowConfig.routingHint,
        readiness_notes: workflowConfig.readinessNotes,
        handoff_notes: workflowConfig.handoffNotes,
      },
      guardrails: {
        user_rules: [],
        compliance_notes: leadCharter.notes || undefined,
      },
      max_personas: 4,
      team_context: {
        team_id: teamId,
        nats_subject: natsSubject,
        user_prompt: userPrompt,
      },
    };
  };

  const handleGenerate = async () => {
    if (!canGenerate || isGenerating) {
      return;
    }

    setIsGenerating(true);
    setError(null);
    appendMetaAgentLog({ level: 'info', message: 'Requesting meta agent personas…' });

    try {
      const request = buildRequestPayload();
      const response = await metaAgentsApi.generate(request);
      updateMetaAgentDrafts(response);
      response.personas.forEach(persona => {
        appendMetaAgentLog({ level: 'success', message: `Persona proposed: ${persona.name} (${persona.category}).` });
      });
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Failed to generate personas');
      clearMetaAgentDrafts();
      appendMetaAgentLog({ level: 'error', message: 'Meta agent generation failed.' });
    } finally {
      setIsGenerating(false);
    }
  };

  const handleAdoptPersona = (persona: MetaAgentPersona) => {
    addAgentRole(persona.draft_id, persona.name);
    const suggestedRole = mapPersonaCategoryToRole(persona.category);
    setTimeout(() => {
      const role = agentRolesRef.current.find(r => r.agentId === persona.draft_id);
      if (role) {
        updateAgentRole(role.id, {
          role: suggestedRole,
          configuration: {
            defaultProvider: persona.default_provider,
            defaultModel: persona.default_model,
            recommendedTools: persona.recommended_tools,
            inputExpectations: persona.input_expectations,
            outputExpectations: persona.output_expectations,
            rejectionCriteria: persona.rejection_criteria,
            securityRequirements: persona.security_requirements,
          }
        });
        appendMetaAgentLog({
          level: 'success',
          message: `Adopted ${persona.name} as ${suggestedRole}.`
        });
      }
    }, 0);
  };

  const renderPersonaCard = (persona: MetaAgentPersona) => {
    const alreadyAdded = agentRoles.some(role => role.agentId === persona.draft_id);

    return (
      <div key={persona.draft_id} className="border border-gray-700 rounded-xl bg-navy-medium p-5 space-y-4">
        <div className="flex items-start justify-between">
          <div>
            <h3 className="text-lg font-semibold text-text-primary">{persona.name}</h3>
            <p className="text-xs text-text-tertiary uppercase tracking-wide">{persona.category}</p>
          </div>
          <div className="text-xs text-text-tertiary">Confidence: {(persona.confidence * 100).toFixed(0)}%</div>
        </div>

        <p className="text-sm text-text-secondary leading-relaxed">{persona.summary}</p>

        <div>
          <h4 className="text-xs text-text-tertiary uppercase tracking-wide mb-1">Responsibilities</h4>
          <ul className="space-y-1 text-sm text-text-secondary list-disc list-inside">
            {persona.responsibilities.map(item => (
              <li key={item}>{item}</li>
            ))}
          </ul>
        </div>

        <div className="grid md:grid-cols-2 gap-4">
          <section>
            <h5 className="text-xs text-text-tertiary uppercase tracking-wide mb-1">Input expectations</h5>
            <ul className="space-y-1 text-sm text-text-secondary list-disc list-inside">
              {persona.input_expectations.map(item => (
                <li key={item}>{item}</li>
              ))}
            </ul>
          </section>
          <section>
            <h5 className="text-xs text-text-tertiary uppercase tracking-wide mb-1">Output expectations</h5>
            <ul className="space-y-1 text-sm text-text-secondary list-disc list-inside">
              {persona.output_expectations.map(item => (
                <li key={item}>{item}</li>
              ))}
            </ul>
          </section>
        </div>

        <div className="grid md:grid-cols-2 gap-4">
          <section>
            <h5 className="text-xs text-text-tertiary uppercase tracking-wide mb-1">Rejection criteria</h5>
            <ul className="space-y-1 text-sm text-text-secondary list-disc list-inside">
              {persona.rejection_criteria.map(item => (
                <li key={item}>{item}</li>
              ))}
            </ul>
          </section>
          <section>
            <h5 className="text-xs text-text-tertiary uppercase tracking-wide mb-1">Security requirements</h5>
            <ul className="space-y-1 text-sm text-text-secondary list-disc list-inside">
              {persona.security_requirements.map(item => (
                <li key={item}>{item}</li>
              ))}
            </ul>
          </section>
        </div>

        <div className="flex flex-wrap gap-2 text-xs text-text-tertiary">
          <span className="px-2 py-1 bg-navy-light/40 border border-gray-700 rounded">Provider: {persona.default_provider}</span>
          <span className="px-2 py-1 bg-navy-light/40 border border-gray-700 rounded">Model: {persona.default_model}</span>
          {persona.recommended_tools.map(tool => (
            <span key={tool} className="px-2 py-1 bg-navy-light/20 border border-gray-700 rounded">{tool}</span>
          ))}
        </div>

        <div className="flex justify-end">
          <Button onClick={() => handleAdoptPersona(persona)} disabled={alreadyAdded} size="sm">
            <Plus className="w-4 h-4 mr-2" />
            {alreadyAdded ? 'Added to team' : 'Add to team'}
          </Button>
        </div>
      </div>
    );
  };

  return (
    <div className="h-full flex flex-col">
      <div className="bg-navy-medium border-b border-gray-700 p-6">
        <div className="flex items-center space-x-3 mb-4">
          <div className="p-2 bg-green-400/20 rounded-lg">
            <Brain className="w-6 h-6 text-green-300" />
          </div>
          <div>
            <h2 className="text-2xl font-bold text-text-primary">Agent Blueprint</h2>
            <p className="text-text-secondary">Let the meta agent design role-ready personas for this team.</p>
          </div>
        </div>

        <div className="flex flex-wrap gap-3 text-xs text-text-tertiary">
          <span className="px-2 py-1 bg-navy-light/40 border border-gray-700 rounded">
            Workflow template: {workflowConfig.workflowTemplate}
          </span>
          <span className="px-2 py-1 bg-navy-light/40 border border-gray-700 rounded">
            Trigger: {workflowConfig.triggerType}
          </span>
          <span className="px-2 py-1 bg-navy-light/40 border border-gray-700 rounded">
            NATS prefix: {workflowConfig.natsChannelPrefix || 'not set'}
          </span>
        </div>
      </div>

      <div className="flex-1 overflow-y-auto p-6 space-y-6">
        <section className="bg-navy-medium/40 border border-gray-700 rounded-lg p-4 grid md:grid-cols-3 gap-4">
          <div>
            <h4 className="text-sm font-semibold text-text-primary mb-1">Mission snapshot</h4>
            <p className="text-sm text-text-secondary leading-relaxed">{missionCadence.mission || 'Define mission earlier in the wizard.'}</p>
          </div>
          <div>
            <h4 className="text-sm font-semibold text-text-primary mb-1">Lead charter</h4>
            <p className="text-sm text-text-secondary leading-relaxed">{leadCharter.responsibilities || 'Summaries from the lead charter inform persona escalations.'}</p>
          </div>
          <div>
            <h4 className="text-sm font-semibold text-text-primary mb-1">Cadence</h4>
            <p className="text-sm text-text-secondary leading-relaxed">{missionCadence.cadence.toUpperCase()}</p>
          </div>
        </section>

        <div className="flex items-center space-x-3">
          <Button onClick={handleGenerate} disabled={!canGenerate || isGenerating} size="sm" className="flex items-center space-x-2">
            {isGenerating ? (
              <>
                <RefreshCcw className="w-4 h-4 mr-1 animate-spin" />
                Generating…
              </>
            ) : (
              <>
                <Zap className="w-4 h-4 mr-1" />
                {metaAgentDrafts.length ? 'Regenerate personas' : 'Generate personas'}
              </>
            )}
          </Button>
          {error && (
            <span className="text-xs text-red-400 flex items-center space-x-2">
              <AlertCircle className="w-4 h-4" />
              <span>{error}</span>
            </span>
          )}
        </div>

        {metaAgentLogs.length > 0 && (
          <div className="bg-navy-light/20 border border-gray-600/40 rounded-lg p-4 space-y-2">
            <h4 className="text-xs text-text-tertiary uppercase tracking-wide flex items-center space-x-2">
              <ShieldCheck className="w-3 h-3" />
              <span>Meta agent activity</span>
            </h4>
            <div className="max-h-36 overflow-y-auto space-y-2">
              {metaAgentLogs.slice(0, 6).map(log => (
                <div key={log.id} className="flex items-start space-x-3 text-xs">
                  <span className="text-text-tertiary">
                    {new Date(log.timestamp).toLocaleTimeString('en-US', { hour: '2-digit', minute: '2-digit' })}
                  </span>
                  <span className={
                    log.level === 'error'
                      ? 'text-red-400'
                      : log.level === 'warning'
                      ? 'text-yellow-400'
                      : log.level === 'success'
                      ? 'text-green-400'
                      : 'text-text-secondary'
                  }>
                    {log.message}
                  </span>
                </div>
              ))}
            </div>
          </div>
        )}

        {metaAgentSafetyNotices.length > 0 && (
          <div className="bg-yellow-400/10 border border-yellow-400/40 rounded-lg p-4 space-y-2">
            <h4 className="text-sm font-semibold text-yellow-300 flex items-center space-x-2">
              <ShieldCheck className="w-4 h-4" />
              <span>Safety notices</span>
            </h4>
            <ul className="text-sm text-text-secondary space-y-1 list-disc list-inside">
              {metaAgentSafetyNotices.map(notice => (
                <li key={notice.message}>{notice.level.toUpperCase()}: {notice.message}</li>
              ))}
            </ul>
          </div>
        )}

        {metaAgentRecommendations.length > 0 && (
          <div className="bg-blue-500/10 border border-blue-500/30 rounded-lg p-4 space-y-2">
            <h4 className="text-sm font-semibold text-blue-300 flex items-center space-x-2">
              <ClipboardList className="w-4 h-4" />
              <span>Workflow recommendations</span>
            </h4>
            <ul className="text-sm text-text-secondary space-y-1 list-disc list-inside">
              {metaAgentRecommendations.map(rec => (
                <li key={rec.subject}>
                  <span className="font-mono text-xs text-text-tertiary mr-2">{rec.subject}</span>
                  {rec.description}
                </li>
              ))}
            </ul>
          </div>
        )}

        {metaAgentDrafts.length > 0 ? (
          <div className="grid gap-4">
            {metaAgentDrafts.map(renderPersonaCard)}
          </div>
        ) : !isGenerating && !error ? (
          <div className="border border-dashed border-gray-600 rounded-lg p-8 text-center text-text-tertiary">
            <Brain className="w-10 h-10 mx-auto mb-3 opacity-40" />
            <p>Generate personas to see meta-agent recommendations tailored to this mission.</p>
          </div>
        ) : null}
      </div>

      <div className="border-t border-gray-700 p-6 bg-navy-deep flex justify-between items-center">
        <div className="text-xs text-text-tertiary">
          Generation ID: {metaAgentGenerationId || '—'}
        </div>
        <div className="flex items-center space-x-2 text-sm text-text-tertiary">
          <Users className="w-4 h-4" />
          <span>{agentRoles.length} agents staged</span>
        </div>
        <Button onClick={handleGenerate} disabled={!canGenerate || isGenerating} size="sm">
          <RefreshCcw className="w-4 h-4 mr-2" />
          {metaAgentDrafts.length ? 'Regenerate' : 'Generate personas'}
        </Button>
      </div>
    </div>
  );
};
