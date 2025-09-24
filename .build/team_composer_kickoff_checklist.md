# Team Composer 2.0 – Kickoff Checklist

## Product & Design
- [ ] Finalize Figma wireframes for six-step wizard + quick-start gallery.
- [ ] Approve copy blocks (mission prompts, lead charter templates, guardrail helper text).
- [ ] Align on “Team Playbook” output format (PDF vs. Markdown vs. in-app).
- [ ] Validate RBAC flows (Viewer vs. Builder vs. Admin) with PM/stakeholders.

## Backend Contracts
- [ ] Define schemas for `/meta/agents/generate` and `/meta/teams/validate` (request/response).
- [ ] Update `TeamDeploymentRequest` with cadence, lead charter, guidelines, meta references.
- [ ] Specify scheduler API (cron, event hooks) and team activation states.
- [ ] Document hidden guardrail injection process and auditing needs.

## Licensing & RBAC Infrastructure
- [ ] Implement feature flag service / config for tier gating (Community, Team, Business, Enterprise).
- [ ] Extend RBAC tables/models to capture roles and tier entitlements.
- [ ] Decide enforcement points (frontend guard, backend middleware) and testing approach.
- [ ] Draft licensing terms + pricing FAQ for GTM alignment.

## Frontend Engineering
- [ ] Refactor `TeamComposer` layout (top stepper, full-width content, helper drawer).
- [ ] Build mission & cadence step with validation and auto-save.
- [ ] Implement lead charter, operating rhythm, guidelines steps.
- [ ] Integrate agent meta agent call with review UI + regenerate flow.
- [ ] Integrate team meta agent validation on review/launch.
- [ ] Build quick-start flow for restricted users (prebuilt personas, limited fields).
- [ ] Implement role-aware UI state (hide advanced features for non-Builder roles).
- [ ] Create Team Playbook summary + export/download placeholder.

## Backend Engineering
- [ ] Stand up meta agent service endpoints (can be stubbed initially).
- [ ] Update scheduler to support recurring team triggers and status updates.
- [ ] Extend Agent Factory pipeline to consume meta agent outputs (personas, guardrails).
- [ ] Implement licensing enforcement in APIs (e.g., reject custom creation for Community tier).
- [ ] Add telemetry for agent runs, team deployments, meta agent usage.

## DevOps / Infra
- [ ] Plan deployment of new services (meta agents, scheduler adjustments) in staging/prod.
- [ ] Ensure NATS and DB capacity for high-frequency teams (load test plan).
- [ ] Update self-host install scripts/docs to include new features and requirements.
- [ ] Set up monitoring/alerting for meta agent failures and scheduler drift.

## QA & Release
- [ ] Write test plan covering quick-start, custom flow, RBAC gating, meta agent error paths.
- [ ] Prepare integration tests with mock meta agent responses.
- [ ] Schedule internal pilot (ops team) and collect feedback.
- [ ] Compile go-live checklist (docs published, support readiness, analytics dashboards).

