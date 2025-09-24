# Claude Task Guidance – Team Composer Revamp Support

## Context
We are revamping the Team Composer experience (mission-first wizard, meta-agent automation). Core mission/cadence step is in progress; legacy steps remain as stubs. TypeScript build still fails due to leftover warnings/errors from earlier UI components. We need assistance cleaning up these legacy areas while primary dev continues focusing on the new flow.

## Goals for This Task
1. **Retire legacy step components**: remove or fully transition old Team Builder steps that are now stubbed, along with any unused imports/styles.
2. **Resolve outstanding TypeScript errors/warnings**: ensure `npm run build` succeeds by addressing unused imports, invalid prop values, missing type annotations, etc., in the components referenced by the build output (see below for starting list).
3. **Keep changes scoped**: avoid modifying the new wizard components (MissionCadenceStep, guideline placeholders) unless necessary for typing fixes.

## Steps
### A. Audit & Remove Legacy Step Code
1. Components to revisit:
   - `frontend/src/components/team-builder/steps/TeamBasicsStep.tsx` (now a placeholder)
   - `frontend/src/components/team-builder/steps/WorkflowTypeStep.tsx`
   - `frontend/src/components/team-builder/steps/DataFlowStep.tsx`
   - `frontend/src/components/team-builder/steps/ExecutiveIntegrationStep.tsx`
   - `frontend/src/components/team-builder/steps/DeployStep.tsx`
2. Confirm they are no longer imported by the new flow (`MissionCadenceStep`, etc.). If truly unused, delete the files and clean up their export/import references.
3. Update any residual exports or index files referencing the removed components.

### B. TypeScript Cleanup (Target the Errors Reported)
Run `npm run build` to reproduce errors; address issues like:
- `onAddToTeam` props: ensure components using `CompactAgentCard` include/remove these props consistently after cleanup.
- Unused imports (`Mail`, `Users`, `Clock`, etc.) and states (`isStepValid`, `onTeamCreate`, `handleTeamCreate`).
- Update any helper functions to satisfy the revised `WizardStep` union (e.g., cases for `mission`, `lead`, `rhythm`, `guidelines`, `review`).
- Fix API type mismatches such as `TeamDeploymentRequest` missing `ai_provider` fields (see `src/pages/ExecutiveBrief.tsx`).
- `ollamaService.ts` errors: ensure `catch (error)` blocks narrow the unknown type (e.g., `if (error instanceof Error)` …).

### C. Re-run Build & Report
1. Re-run `npm run build` to ensure TypeScript compilation passes.
2. Summarize which files changed and confirm no new errors were introduced.
3. Note any issues that remain blocked (e.g., if backend schema adjustments are required) and log them in `.build/agent_state.md` if needed.

## Deliverables
- Cleaned-up repository with unused legacy components removed and TypeScript build passing.
- Brief summary of changes and remaining risks posted in the agent state log (leave a note in `.build/agent_state.md` under “Current Progress” if major refactors were done).
- No modifications to new mission/lead/rhythm steps beyond what’s necessary for compilation.

## Notes
- Align with existing formatting (Prettier/ESLint). Use `npm run lint` if helpful.
- Avoid touching backend or licensing scaffolding; this effort is front-end cleanup only.
- If deletions affect other pages (e.g., `AgentPersonas`), ensure replacements are in place (quick-start library still functional).
- Coordinate via `git status` to keep changes scoped for handoff back to the main revamp work.

