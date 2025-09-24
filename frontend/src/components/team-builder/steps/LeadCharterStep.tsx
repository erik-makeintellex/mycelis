import React, { useEffect, useMemo, useState } from 'react';
import { ShieldCheck, ClipboardCheck, MessageSquare, Bell, Users, CheckCircle, AlertCircle } from 'lucide-react';
import { useTeamContext, useStepContext, useValidationContext } from '../../../contexts/TeamBuilderWorkflow';
import { Input } from '../../ui/Input';
import { Textarea } from '../../ui/Textarea';
import { Select } from '../../ui/Select';
import { Button } from '../../ui/Button';

const reportingFormats = [
  { value: 'executive-summary', label: 'Executive summary (bullet points)' },
  { value: 'detailed-brief', label: 'Detailed brief with attachments' },
  { value: 'live-standup', label: 'Live stand-up summary' },
  { value: 'custom', label: 'Custom format' }
];

const reportingCadences = [
  { value: 'match-team-cadence', label: 'Match overall team cadence' },
  { value: 'per-run', label: 'After every run' },
  { value: 'daily', label: 'Daily roll-up' },
  { value: 'weekly', label: 'Weekly digest' }
];

const splitLines = (value: string): string[] =>
  value
    .split('\n')
    .map((entry) => entry.trim())
    .filter((entry) => entry.length > 0);

export const LeadCharterStep: React.FC = () => {
  const { leadCharter, updateLeadCharter } = useTeamContext();
  const { nextStep, previousStep, markStepComplete } = useStepContext();
  const { validateCurrentStep } = useValidationContext();

  const [leadRole, setLeadRole] = useState(leadCharter.leadRole);
  const [responsibilities, setResponsibilities] = useState(leadCharter.responsibilities);
  const [reportingFormat, setReportingFormat] = useState(leadCharter.reportingFormat || '');
  const [reportingCadence, setReportingCadence] = useState(leadCharter.reportingCadence || 'match-team-cadence');
  const [escalationPath, setEscalationPath] = useState(leadCharter.escalationPath);
  const [communicationInput, setCommunicationInput] = useState(leadCharter.communicationChannels.join('\n'));
  const [deliveryInput, setDeliveryInput] = useState(leadCharter.deliveryArtifacts.join('\n'));
  const [notes, setNotes] = useState(leadCharter.notes);
  const [hasUnsavedChanges, setHasUnsavedChanges] = useState(false);

  useEffect(() => {
    setLeadRole(leadCharter.leadRole);
    setResponsibilities(leadCharter.responsibilities);
    setReportingFormat(leadCharter.reportingFormat);
    setReportingCadence(leadCharter.reportingCadence || 'match-team-cadence');
    setEscalationPath(leadCharter.escalationPath);
    setCommunicationInput(leadCharter.communicationChannels.join('\n'));
    setDeliveryInput(leadCharter.deliveryArtifacts.join('\n'));
    setNotes(leadCharter.notes);
    setHasUnsavedChanges(false);
  }, [leadCharter]);

  const persist = () => {
    updateLeadCharter({
      leadRole,
      responsibilities,
      reportingFormat,
      reportingCadence,
      escalationPath,
      communicationChannels: splitLines(communicationInput),
      deliveryArtifacts: splitLines(deliveryInput),
      notes
    });
  };

  useEffect(() => {
    if (!hasUnsavedChanges) {
      return;
    }

    const timeoutId = window.setTimeout(() => {
      persist();
      setHasUnsavedChanges(false);
    }, 400);

    return () => window.clearTimeout(timeoutId);
  }, [hasUnsavedChanges, leadRole, responsibilities, reportingFormat, reportingCadence, escalationPath, communicationInput, deliveryInput, notes]);

  const handleTextChange = (setter: (value: string) => void) => (event: React.ChangeEvent<HTMLInputElement | HTMLTextAreaElement>) => {
    setter(event.target.value);
    setHasUnsavedChanges(true);
  };

  const handleNext = () => {
    persist();
    const errors = validateCurrentStep();
    if (errors.length === 0) {
      markStepComplete('lead');
      nextStep();
    }
  };

  const canProceed = responsibilities.trim().length > 0 && reportingFormat.trim().length > 0 && escalationPath.trim().length > 0;

  const cadenceLabel = useMemo(() => {
    const option = reportingCadences.find((item) => item.value === reportingCadence);
    return option?.label || 'Match overall cadence';
  }, [reportingCadence]);

  return (
    <div className="h-full flex flex-col">
      <div className="bg-navy-medium border-b border-gray-700 px-12 py-8">
        <div className="flex items-center space-x-3 mb-4">
          <div className="p-2 bg-teal-400/20 rounded-lg">
            <ShieldCheck className="w-6 h-6 text-teal-300" />
          </div>
          <div>
            <h2 className="text-2xl font-bold text-text-primary">Team Lead Charter</h2>
            <p className="text-text-secondary">Define how the lead coordinates, reports, and escalates issues</p>
          </div>
        </div>
        <div className="flex items-center space-x-2 text-sm text-text-tertiary">
          <span>Step 2 of 6</span>
          <span>•</span>
          <span className={canProceed ? 'text-green-400' : 'text-yellow-400'}>
            {canProceed ? 'Charter ready' : 'Complete required fields'}
          </span>
          {hasUnsavedChanges && (
            <>
              <span>•</span>
              <span className="text-yellow-400">Saving…</span>
            </>
          )}
        </div>
      </div>

      <div className="flex-1 overflow-y-auto px-12 py-8 space-y-12">
        <section className="space-y-4">
          <div className="flex items-center space-x-3">
            <Users className="w-5 h-5 text-blue-electric" />
            <span className="text-lg font-semibold text-text-primary">Lead Role & Mandate</span>
          </div>
          <Input
            value={leadRole}
            onChange={handleTextChange(setLeadRole)}
            placeholder="e.g., Compliance Team Lead"
            className="text-base"
          />
          <Textarea
            value={responsibilities}
            onChange={handleTextChange(setResponsibilities)}
            placeholder="Outline the key duties, decision authority, and oversight scope for this lead"
            rows={4}
            className="text-base"
          />
          <div className="bg-navy-light/20 border border-gray-600/30 rounded-lg p-4 text-left">
            <p className="text-xs text-text-secondary leading-relaxed">
              A clear charter keeps meta agents aligned on who drives outcomes, who signs off reports, and when to escalate.
            </p>
          </div>
        </section>

        <section className="space-y-4">
          <div className="flex items-center space-x-3">
            <ClipboardCheck className="w-5 h-5 text-purple-400" />
            <span className="text-lg font-semibold text-text-primary">Reporting & Deliverables</span>
            <span className="text-red-400 text-sm font-medium">*</span>
          </div>
          <Select value={reportingFormat} onChange={(value) => { setReportingFormat(value); setHasUnsavedChanges(true); }}>
            <Select.Option value="">Select a reporting format…</Select.Option>
            {reportingFormats.map((option) => (
              <Select.Option key={option.value} value={option.value}>
                {option.label}
              </Select.Option>
            ))}
          </Select>
          <Select value={reportingCadence} onChange={(value) => { setReportingCadence(value); setHasUnsavedChanges(true); }}>
            {reportingCadences.map((option) => (
              <Select.Option key={option.value} value={option.value}>
                {option.label}
              </Select.Option>
            ))}
          </Select>
          <Textarea
            value={deliveryInput}
            onChange={(event) => { setDeliveryInput(event.target.value); setHasUnsavedChanges(true); }}
            placeholder="List expected artifacts per run (one per line), e.g.\nDaily compliance digest\nEscalation summary"
            rows={4}
          />
          <p className="text-xs text-text-tertiary">
            Current cadence guidance: <span className="text-text-secondary">{cadenceLabel}</span>
          </p>
        </section>

        <section className="space-y-4">
          <div className="flex items-center space-x-3">
            <Bell className="w-5 h-5 text-orange-400" />
            <span className="text-lg font-semibold text-text-primary">Escalation & Communication</span>
            <span className="text-red-400 text-sm font-medium">*</span>
          </div>
          <Textarea
            value={escalationPath}
            onChange={handleTextChange(setEscalationPath)}
            placeholder="Who gets alerted, in what order, and within what SLA?"
            rows={4}
          />
          <Textarea
            value={communicationInput}
            onChange={(event) => { setCommunicationInput(event.target.value); setHasUnsavedChanges(true); }}
            placeholder="Primary channels (one per line), e.g.\nSlack #compliance-alerts\nEmail: compliance@company.com"
            rows={4}
          />
          <Textarea
            value={notes}
            onChange={handleTextChange(setNotes)}
            placeholder="Optional notes or playbook instructions for the lead"
            rows={3}
          />
        </section>

        <section className="bg-navy-medium/40 border border-gray-700/40 rounded-lg p-5 space-y-3 text-left">
          <div className="flex items-start space-x-3">
            <MessageSquare className="w-5 h-5 text-blue-electric mt-1" />
            <div>
              <p className="text-sm text-text-primary font-semibold">How this informs meta agents</p>
              <p className="text-sm text-text-secondary leading-relaxed">
                These details teach the meta agent what leadership persona to generate, how they hand off reports, and what guardrails they enforce across the team.
              </p>
            </div>
          </div>
        </section>
      </div>

      <div className="border-t border-gray-700 px-12 py-6 flex justify-between items-center">
        <Button variant="ghost" onClick={previousStep} className="px-6">
          ← Back to Mission
        </Button>
        <div className="flex items-center space-x-2 text-sm text-text-tertiary">
          {canProceed ? (
            <>
              <CheckCircle className="w-4 h-4 text-green-400" />
              <span>Lead charter ready</span>
            </>
          ) : (
            <>
              <AlertCircle className="w-4 h-4 text-yellow-400" />
              <span>Complete required fields to continue</span>
            </>
          )}
        </div>
        <Button onClick={handleNext} disabled={!canProceed} size="lg" className="px-8 py-3 font-semibold">
          Continue to Operating Rhythm →
        </Button>
      </div>
    </div>
  );
};

