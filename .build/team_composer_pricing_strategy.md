# Team Composer Pricing & Licensing Strategy

## 1. Packaging Overview
### Freeware (Community)
- **License**: Apache 2.0 (self-host) + optional cloud sandbox.
- **Scope**: Prebuilt quick-start teams only; daily/weekly scheduling; basic email notifications.
- **Limits**: 3 active teams, no custom agent manifestation, Viewer-level access, community support.
- **Purpose**: Adoption funnel, experimentation playground, OSS goodwill.

### Team Tier
- **Target**: Mid-sized departments adopting recurring agent workflows.
- **Delivery**: SaaS subscription ($79–$129 per active user/month) or self-host license (~$999/site/year).
- **Unlocks**:
  - Custom agent/team creation via meta agents.
  - Hourly + event-driven scheduling, unlimited teams.
  - Viewer/Builder/Admin RBAC, baseline connector pack (Email, Slack, webhooks).
  - Usage pool (≈25k agent runs/month) with overage options.
  - Business-hours support, analytics dashboards.

### Business Tier
- **Target**: Multiple departments, heavier orchestration needs.
- **Pricing**: $199–$249 per active user/month SaaS or ~$6k/site/year self-host.
- **Feature adds**:
  - Multi-workspace management, cross-team NATS federation.
  - Expanded connector catalog (Jira, ServiceNow, Datadog, etc.).
  - SAML SSO, advanced audit logs, 100k+ agent runs/month.
  - Priority support (1-hour SLA), quarterly reviews.

### Enterprise Tier
- **Target**: Large organizations, regulated/air-gapped deployments.
- **Pricing**: Custom annual contracts (six-figure baseline).
- **Feature adds**:
  - Unlimited usage (fair use), dedicated TAM, 24/7 support.
  - Private MCP connectors, custom policy packs, workspace isolation.
  - Full RBAC with custom roles, diagnostics, incident hooks.
  - On-prem NATS federation & optional managed hosting.

## 2. Value Metrics
- **Agent Runs / Month**: Scales with automation throughput.
- **Active Teams / Workspaces**: Mirrors real business structure.
- **Connector Packs**: Optional add-ons (notifications, ITSM, CRM, etc.).

## 3. Adoption Paths
1. Community → Team: unlock custom meta agents, connectors, hourly scheduling.
2. Team → Business: multi-workspace, advanced connectors, SSO, analytics.
3. Business → Enterprise: compliance, isolation, unlimited scale, premium support.

## 4. Feature Flag Enforcement
- Establish central licensing service controlling:
  - Team creation limits.
  - Access to meta-agent authoring screens.
  - MCP connectors beyond baseline.
  - RBAC role editing and analytics visibility.
- Flags consumed by UI + backend to prevent unauthorized operations.

## 5. RBAC & UX Considerations
- **Viewer**: Access quick-start teams, launch prebuilt workflows.
- **Builder**: Create/edit custom teams; gated by license.
- **Admin**: Manage guardrails, roles, connectors.
- Quick-start gallery remains available for all tiers.
- Custom agent wizard surfaces only when license + role permit.

## 6. Self-Host & Deployment Models
- Community/Team tiers installable on high-powered local machines (Ollama, vLLM, LM Studio compatible).
- Enterprise supports air-gapped networks with managed metadata exports.
- Provide reference architectures for k8s, docker-compose, and bare-metal.

## 7. Next Steps
1. Implement licensing feature flags + RBAC enforcement.
2. Update Team Composer UI to respect tier gating (quick-start vs custom flow).
3. Document upgrade paths and self-host requirements.
4. Align backend meta-agent APIs with tier limitations (e.g., no custom payloads for Community).
5. Finalize pricing tables and legal docs ahead of enterprise launch.

