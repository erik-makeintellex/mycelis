# Team Composer 2.0 – Product Requirements Document

## 1. Background & Problem Statement
Non-technical operators need to stand up recurring, multi-agent teams that execute on a defined cadence (hourly, daily, weekly, etc.). The existing Team Composer surfaces low-level configuration knobs (workflow type, agent roles, data flow) and spreads them across three cramped columns. The result is confusion, poor adoption, and teams that rarely ship production-ready work. Additionally, backend meta agents already exist to transform user intent into safety-compliant personas and NATS-backed workflows, but the current UI does not gather the intent needed to trigger them effectively.

## 2. Vision & Goals
Deliver a guided, story-driven experience that lets an operator:
- Describe the mission, cadence, and desired outcomes for a recurring team.
- Define a clear charter for the team lead, including reporting expectations and escalation paths.
- Capture operating rhythm, workflow pattern, and guardrails in approachable language.
- Let the platform’s meta agents generate detailed personas, safety rules, and NATS topology automatically.
- Review a “Team Playbook” summary and launch confidently, knowing backend safety rails remain enforced.

Success metrics:
- 80% of users finish team creation within 15 minutes.
- ≥70% of new teams include at least one auto-generated persona accepted without manual edits.
- 90% of deployed teams contain required lead charter and cadence fields (currently <10%).

## 3. Personas & Users
- **Operations Lead (primary):** Non-technical program manager responsible for standing up continuous workflows (compliance monitoring, daily reporting). Needs guardrails, templates, and reassurance around safety/legal coverage.
- **Domain Specialist (secondary):** Subject-matter expert who can describe tasks but not the technical wiring. Needs guided prompts and sample language, can iterate on guardrails.
- **Admin / Governance (tertiary):** Wants visibility into user-provided rules vs. platform-enforced policies.
- **Platform Owner (licensing):** Decides whether an org runs the prebuilt/free tier or upgrades to custom team authoring. Needs clear upgrade path and hosting options (self-host vs. managed).

## 4. Functional Requirements
### 4.1 Wizard Structure
1. **Mission & Cadence**
   - Inputs: mission statement, cadence selection (hourly / daily / weekly / custom cron), success metrics, primary stakeholders.
   - Output: Mission brief for meta agents.
2. **Team Lead Charter**
   - Inputs: lead responsibilities, reporting format, escalation path, SLA expectations.
   - Output: Lead blueprint with required deliverables per cadence.
3. **Operating Rhythm & Workflow Blueprint**
   - Guided templates (Continuous Monitoring, Research Relay, Report Studio, Custom).
   - Captures trigger source, NATS channel naming seed, coordination style (relay/pods/hub), dependencies.
4. **Agent Blueprint & Generation**
   - Step collects high-level tasks and “must-have”/“must-not” constraints per role bucket.
   - On submit triggers agent meta agent; user reviews generated personas (name, capabilities, tools, safety notes) and can request adjustments.
5. **Guidelines & Guardrails**
   - User-provided guardrails: tone, legal caveats, brand guidance, redlines, comms cadence.
   - UI indicates platform safety rules always apply and previews only user-visible ones.
6. **Review & Launch**
   - Playbook summary: mission, cadence, lead charter, roster, workflow diagram, guardrails, delivery artifacts.
   - Final confirmation triggers team meta agent to validate and activate NATS topology.

### 4.2 Meta Agent Integrations
- **Agent Meta Agent API**
  - Input schema: mission context, role intents, user guardrails, cadence.
  - Output: persona definitions (name, capabilities, MCP profile suggestions, safety/legality rules).
- **Team Meta Agent API**
  - Input schema: full team composition + cadence + lead charter + workflow template.
  - Output: validated roster, NATS routing map, compliance checklist, deployment payload.
- **Baseline Agent Library**
  - Provide a quick-start bundle (Researcher, Writer, Summarizer/Lead, Notifier) mapped to existing MCP tools (`enhanced_web_search`, `enhanced_file_system`, `write_text_file`, notifications stub).
  - Library personas read-only for restricted users; advanced users can clone and extend.
- **Agent Library Lifecycle**
  - Maintain versioned personas with origin metadata (system vs. meta agent vs. user).
  - Meta agent regeneration can create new versions but must respect platform safety guardrails.
  - Provide “refresh team” flow to reapply latest library/meta updates without manual reconfiguration.

### 4.3 Scheduling & Persistence
- Scheduler UI collects cadence and hands off to backend job scheduler.
- All user guardrails stored separately from immutable platform guardrails (for audit).
- Team status page should show next run time and assigned playbook after deployment (out of scope but document requirement).
- **Control & Permissions**
  - Meta agents run as backend services; standard users trigger them but cannot modify their core logic.
  - Enterprise admins can layer additional guardrails/policies but cannot remove built-in safety rules.
- **n8n Integration (Future Enhancement)**
  - Once core Team Composer workflows ship, expose webhook/API surfaces so N8N workflows can launch teams, refresh playbooks, and consume outputs.
  - Ensure meta agent triggers can be orchestrated via N8N nodes for developer pipelines without impacting non-technical UX.

## 5. Non-Functional Requirements
- Maintain Black/ESLint standards; ensure TypeScript types cover new payloads.
- Loading states for meta-agent generation (≤5s target, with spinner and explanatory copy).
- Accessibility: stepper and forms keyboard navigable, high contrast.
- Internationalization-ready copy (no hard-coded dates/currency).
- RBAC friendly: surface capabilities based on user role (Viewer → use only preset teams, Builder → author custom agents, Admin → manage guardrails). No data leakage of hidden safety rules.

## 6. User Experience Principles
- “One big idea per screen”: full-width canvas per step with supportive side helper panel (optional).
- Conversational prompts with examples (“Example mission: Daily AI compliance digest for FinOps leadership”).
- Inline education: small info cards explaining meta agents, safety layers, and NATS automation.
- Preview becomes shareable Team Playbook, not a static column.
- Role-aware UI states: quick-start gallery emphasized for basic users; custom flow unlocked when role permits.

## 7. Open Questions
- Should cadence scheduling integrate with existing cron manager or new workflow service?
- What escalation channels should be supported for team lead (email, Slack, webhook)?
- Do we need a catalog of predefined guardrail templates per industry?
- How to license quick-start vs. custom creation (OSS core + paid feature flags)?
- What’s the minimum set of self-host deployment docs for air-gapped enterprises?

## 8. Dependencies & Risks
- Requires backend support for new fields (`cadence`, `lead_charter`, `guidelines`, `meta_agent_request_id`).
- Meta agent endpoints must return deterministic structures; schema contract TBD.
- Risk: meta agents produce personas that don’t meet compliance; need rejection path & user feedback.
- Risk: scheduler capacity for many hourly tasks; load testing required.
- Risk: baseline library drift vs. generated personas—needs versioning and controlled rollout.
- Need RBAC service (or feature flag) to enforce tiered access. Delay here blocks release gating.
- Licensing clarity (OSS Apache core + commercial add-ons?) to avoid confusion at launch.

## 9. Release Criteria
- All six steps implemented with responsive layout.
- Meta agent generation flows tested end-to-end in staging with sample missions.
- “Team Playbook” export (PDF or Markdown) available or ticketed separately.
- Documentation: user guide, governance note describing hidden guardrails.
- RBAC tested: user restricted to quick-start teams cannot access custom persona authoring.
- Licensing doc published (self-host OSS core; paid enterprise unlocks custom creation + multi-team NATS federation).
