# Team Composer 2.0 – Development Plan

## Phase 0 – Discovery & Contracts (Week 1)
- Finalize API contracts with backend for:
  - `POST /meta/agents/generate` (agent meta agent)
  - `POST /meta/teams/validate` (team meta agent)
  - Extended `TeamDeploymentRequest` (`cadence`, `lead_charter`, `guidelines`, `meta_ruleset_ids`).
- UX workshop: wireframes for the six-step wizard, helper copy, Team Playbook layout.
- Validate scheduler integration approach (existing cron service vs. worker queue).
- Define access tiers and RBAC matrix (Viewer, Builder, Admin) aligning with licensing model (OSS core vs. paid enterprise).
- Draft licensing doc referencing open-core precedents (e.g., n8n) with self-host allowance + managed offering pricing levers.
- Output: signed-off schemas + Figma storyboard.

## Phase 1 – UI Foundation (Weeks 2-3)
- Refactor `TeamComposer` layout:
  - Replace three-column view with top stepper, full-width content, optional helper rail.
  - Implement new step shell component with consistent navigation, auto-save, and progress logic.
- Build Mission & Cadence step UI with validation and typed state.
- Implement Lead Charter step with templated prompts and preview script.
- Update Context/State management to include new fields (`mission`, `cadence`, `leadCharter`, `guidelines`).
- Add role-aware guards in state (hide advanced tabs for Viewer tier, enable quick-start presets by default).
- Document baseline agent library and expose read-only quick-start personas within the UI.

## Phase 2 – Workflow & Guidelines (Weeks 3-4)
- Implement Operating Rhythm step with workflow templates, trigger capture, NATS preview.
- Build Guidelines & Guardrails step with dual-layer display (platform vs. user-defined).
- Add helper card components explaining meta agents, safety layers, NATS.
- Ensure state persists between sessions (localStorage or backend draft save).
- Ship quick-start team gallery backed by baseline MCP personas for restricted users.
- Implement “refresh from library” hooks so generated teams can re-sync with updated personas.

## Phase 3 – Meta Agent Integration (Weeks 4-5)
- Wire Agent Blueprint step to call agent meta agent; handle loading, success, retry states.
- Surface generated personas for review/edit; allow “Regenerate with adjustments”.
- Invoke team meta agent on Review step; display validation results and warnings.
- Persist final configuration via backend API (team creation endpoint).
- Respect tier caps (quick-start users submit via preset payload, enterprise users get full meta agent form).
- Version meta-agent outputs and store provenance so teams know which persona version they’re using.
- Enforce permissions so meta agents remain backend-managed (users trigger flows, admins can append policies).
- After core wizard + meta agent flows ship, plan N8N connectors/nodes to trigger meta agent generation and consume team outputs.

## Phase 4 – Review & Launch Experience (Week 6)
- Build Team Playbook summary view (collapsible sections, export button placeholder).
- Implement scheduling confirmation UI (show next run time, allow immediate kickoff).
- Add success screen with CTAs (view team status, duplicate team, return to library).
- Implement licensing gates in UI for multi-team orchestration and custom persona creation.

## Phase 5 – QA, Docs, & Rollout (Weeks 7-8)
- Automated tests: unit (React testing library), integration (meta agent mock), e2e (Playwright scenario).
- Performance & accessibility checks (Lighthouse, keyboard navigation audit).
- Documentation: user guide, governance memo on hidden guardrails, onboarding video script.
- Pilot rollout with internal ops team; collect feedback, iterate, then GA release.
- Publish licensing FAQ (self-host vs. managed, quick-start vs. enterprise) and RBAC admin guide.

## Cross-Cutting Tasks
- **Design system alignment:** update typography, spacing tokens for new screens.
- **Analytics:** instrument step completion, regeneration requests, launch events.
- **Error handling:** consistent toast/dialog for meta agent failures or scheduler issues.
- **RBAC Enforcement:** backend middleware + front-end guards; ensure agents understand role payloads.
- **Licensing hooks:** feature flag service or config for OSS vs. commercial modules.

## Staffing & Collaboration
- Frontend (2 engineers): UI foundation, state management, integration.
- Backend (1 engineer): API contracts, meta agent orchestration, scheduler integration.
- Design (1): UX flows, copy, playbook visuals.
- PM/EM: requirement alignment, release readiness checklist.

## Milestones
1. **M0 (end Week 1):** Contracts + storyboard approved.
2. **M1 (end Week 3):** New wizard shell + first two steps functional.
3. **M2 (end Week 5):** Meta agent calls integrated end-to-end.
4. **M3 (end Week 6):** Playbook + launch flow complete.
5. **GA (end Week 8):** QA sign-off, docs complete, pilot feedback addressed.
