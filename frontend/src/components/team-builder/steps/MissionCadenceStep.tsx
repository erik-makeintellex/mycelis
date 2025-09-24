import React, { useEffect, useMemo, useState } from 'react';
import { Target, Flag, Clock, Users, CheckCircle, AlertCircle, Calendar } from 'lucide-react';
import { useTeamContext, useStepContext, useValidationContext } from '../../../contexts/TeamBuilderWorkflow';
import { Input } from '../../ui/Input';
import { Textarea } from '../../ui/Textarea';
import { Select } from '../../ui/Select';
import { Button } from '../../ui/Button';

const cadenceOptions = [
  { value: 'hourly', label: 'Hourly – run every hour on the hour' },
  { value: 'daily', label: 'Daily – run once per day' },
  { value: 'weekly', label: 'Weekly – run once per week' },
  { value: 'event', label: 'Event Driven – triggered by external signal' },
  { value: 'custom', label: 'Custom Cron Expression' }
];

const splitLines = (value: string): string[] =>
  value
    .split('\n')
    .map((entry) => entry.trim())
    .filter((entry) => entry.length > 0);

export const MissionCadenceStep: React.FC = () => {
  const { teamBasics, updateTeamBasics, missionCadence, updateMissionCadence } = useTeamContext();
  const { nextStep, markStepComplete } = useStepContext();
  const { validateCurrentStep } = useValidationContext();

  const [teamName, setTeamName] = useState(teamBasics.name);
  const [mission, setMission] = useState(missionCadence.mission || teamBasics.mission);
  const [primaryOutcome, setPrimaryOutcome] = useState(missionCadence.primaryOutcome);
  const [cadence, setCadence] = useState(missionCadence.cadence);
  const [customCron, setCustomCron] = useState(missionCadence.customCron);
  const [startTime, setStartTime] = useState(missionCadence.startTime);
  const [timezone, setTimezone] = useState(missionCadence.timezone);
  const [stakeholdersInput, setStakeholdersInput] = useState(missionCadence.stakeholders.join('\n'));
  const [metricsInput, setMetricsInput] = useState(missionCadence.successMetrics.join('\n'));
  const [cadenceNotes, setCadenceNotes] = useState(missionCadence.cadenceNotes);
  const [hasUnsavedChanges, setHasUnsavedChanges] = useState(false);

  useEffect(() => {
    setTeamName(teamBasics.name);
  }, [teamBasics.name]);

  useEffect(() => {
    setMission(missionCadence.mission || teamBasics.mission);
    setPrimaryOutcome(missionCadence.primaryOutcome);
    setCadence(missionCadence.cadence);
    setCustomCron(missionCadence.customCron);
    setStartTime(missionCadence.startTime);
    setTimezone(missionCadence.timezone);
    setStakeholdersInput(missionCadence.stakeholders.join('\n'));
    setMetricsInput(missionCadence.successMetrics.join('\n'));
    setCadenceNotes(missionCadence.cadenceNotes);
    setHasUnsavedChanges(false);
  }, [missionCadence, teamBasics.mission]);

  const persist = () => {
    updateTeamBasics({ name: teamName, mission });
    updateMissionCadence({
      mission,
      primaryOutcome,
      cadence,
      customCron,
      startTime,
      timezone,
      stakeholders: splitLines(stakeholdersInput),
      successMetrics: splitLines(metricsInput),
      cadenceNotes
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
  }, [hasUnsavedChanges, teamName, mission, primaryOutcome, cadence, customCron, startTime, timezone, stakeholdersInput, metricsInput, cadenceNotes]);

  const handleTextChange = (setter: (value: string) => void) => (event: React.ChangeEvent<HTMLInputElement | HTMLTextAreaElement>) => {
    setter(event.target.value);
    setHasUnsavedChanges(true);
  };

  const handleCadenceChange = (value: string) => {
    setCadence(value as typeof cadence);
    setHasUnsavedChanges(true);
  };

  const cadenceSummary = useMemo(() => {
    const option = cadenceOptions.find((item) => item.value === cadence);
    if (!option) {
      return '';
    }
    return option.label;
  }, [cadence]);

  const handleNext = () => {
    persist();
    const errors = validateCurrentStep();
    if (errors.length === 0) {
      markStepComplete('mission');
      nextStep();
    }
  };

  const canProceed = teamName.trim().length > 0 && mission.trim().length > 0 && (cadence !== 'custom' || customCron.trim().length > 0);

  return (
    <div className="h-full flex flex-col">
      <div className="bg-navy-medium border-b border-gray-700 px-12 py-8">
        <div className="flex items-center space-x-3 mb-4">
          <div className="p-2 bg-blue-electric/20 rounded-lg">
            <Flag className="w-6 h-6 text-blue-electric" />
          </div>
          <div>
            <h2 className="text-2xl font-bold text-text-primary">Team Mission & Cadence</h2>
            <p className="text-text-secondary">Define what this team delivers and how often it runs</p>
          </div>
        </div>
        <div className="flex items-center space-x-2 text-sm text-text-tertiary">
          <span>Step 1 of 6</span>
          <span>•</span>
          <span className={canProceed ? 'text-green-400' : 'text-yellow-400'}>
            {canProceed ? 'Ready to continue' : 'Fill required fields'}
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
            <Target className="w-5 h-5 text-blue-electric" />
            <span className="text-lg font-semibold text-text-primary">Team Identity</span>
            <span className="text-red-400 text-sm font-medium">*</span>
          </div>
          <Input
            value={teamName}
            onChange={handleTextChange(setTeamName)}
            placeholder="e.g., Compliance Monitoring Crew"
            className="text-lg h-12"
          />
          <div className="bg-navy-light/20 border border-blue-electric/20 rounded-lg p-4 text-left">
            <p className="text-xs text-text-secondary leading-relaxed">
              <span className="text-blue-electric font-semibold">Quick-start library tip:</span> Begin with our curated Research, Writer, Summarizer, and Notify agents.
              You can refine or regenerate roles later once the team mission is locked in.
            </p>
          </div>
          <Textarea
            value={mission}
            onChange={handleTextChange(setMission)}
            placeholder="Summarize the team mission in one or two sentences"
            rows={4}
            className="text-base"
          />
          <div className="bg-navy-light/20 border border-green-400/20 rounded-lg p-4 text-left">
            <p className="text-xs text-text-secondary leading-relaxed">
              <span className="text-green-400 font-semibold">Meta agent assist:</span> This mission guides the agent generator to craft detailed personas.
              The lead charter step will shape how the summary is reported back to you.
            </p>
          </div>
          <Textarea
            value={primaryOutcome}
            onChange={handleTextChange(setPrimaryOutcome)}
            placeholder="Describe the outcome or primary deliverable produced each run"
            rows={3}
            className="text-base"
          />
        </section>

        <section className="space-y-4">
          <div className="flex items-center space-x-3">
            <Clock className="w-5 h-5 text-purple-400" />
            <span className="text-lg font-semibold text-text-primary">Cadence & Timetable</span>
            <span className="text-red-400 text-sm font-medium">*</span>
          </div>
          <Select value={cadence} onChange={handleCadenceChange}>
            {cadenceOptions.map((option) => (
              <Select.Option key={option.value} value={option.value}>
                {option.label}
              </Select.Option>
            ))}
          </Select>
          {cadence === 'custom' && (
            <Input
              value={customCron}
              onChange={handleTextChange(setCustomCron)}
              placeholder="Cron expression, e.g., 0 */2 * * *"
              className="text-base"
            />
          )}
          <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
            <div>
              <label className="text-sm text-text-secondary mb-2 block">Preferred start time</label>
              <Input
                type="time"
                value={startTime}
                onChange={handleTextChange(setStartTime)}
                className="text-base"
              />
            </div>
            <div>
              <label className="text-sm text-text-secondary mb-2 block">Timezone</label>
              <Input
                value={timezone}
                onChange={handleTextChange(setTimezone)}
                placeholder="e.g., America/Chicago"
                className="text-base"
              />
            </div>
          </div>
          {cadenceSummary && (
            <p className="text-sm text-text-tertiary flex items-center space-x-2">
              <CheckCircle className="w-4 h-4 text-green-400" />
              <span>{cadenceSummary}</span>
            </p>
          )}
          <Textarea
            value={cadenceNotes}
            onChange={handleTextChange(setCadenceNotes)}
            placeholder="Add any nuance around schedule exceptions, blackout periods, or dependencies"
            rows={3}
            className="text-base"
          />
        </section>

        <section className="space-y-4">
          <div className="flex items-center space-x-3">
            <Users className="w-5 h-5 text-green-400" />
            <span className="text-lg font-semibold text-text-primary">Stakeholders & Success Metrics</span>
          </div>
          <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
            <div className="space-y-3">
              <label className="text-sm text-text-secondary">Stakeholders (one per line)</label>
              <Textarea
                value={stakeholdersInput}
                onChange={handleTextChange(setStakeholdersInput)}
                placeholder="e.g., FinOps Leadership\nCompliance Officer\nSecurity Team"
                rows={5}
              />
            </div>
            <div className="space-y-3">
              <label className="text-sm text-text-secondary">Success metrics (one per line)</label>
              <Textarea
                value={metricsInput}
                onChange={handleTextChange(setMetricsInput)}
                placeholder="e.g., Daily summary delivered by 09:30\nNo critical alerts unresolved > 2 hours"
                rows={5}
              />
            </div>
          </div>
        </section>

        <section className="bg-navy-medium border border-gray-700 rounded-lg p-5 space-y-3">
          <div className="flex items-start space-x-3">
            <Calendar className="w-5 h-5 text-blue-electric mt-1" />
            <div>
              <p className="text-sm text-text-primary font-semibold">What happens next?</p>
              <p className="text-sm text-text-secondary">
                The mission and cadence feed our meta agents so they can propose the right mix of specialists and configure the scheduler.
                You can adjust any detail later before launch.
              </p>
            </div>
          </div>
        </section>
      </div>

      <div className="border-t border-gray-700 px-12 py-6 flex justify-between items-center">
        <div className="flex items-center space-x-2 text-sm text-text-tertiary">
          {canProceed ? (
            <>
              <CheckCircle className="w-4 h-4 text-green-400" />
              <span>Mission ready</span>
            </>
          ) : (
            <>
              <AlertCircle className="w-4 h-4 text-yellow-400" />
              <span>Complete required fields to continue</span>
            </>
          )}
        </div>
        <Button onClick={handleNext} disabled={!canProceed} size="lg" className="px-8 py-3 font-semibold">
          Continue to Lead Charter →
        </Button>
      </div>
    </div>
  );
};

