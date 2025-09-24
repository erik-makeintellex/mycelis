# Team Composer 2.0 – Architecture Diagram (Textual)

```
+--------------------------------------------------------------+
|                        User Interface                        |
|  - Team Composer Wizard (6 steps)                            |
|  - Quick-start Gallery (tier gated)                          |
|  - Team Playbook Preview                                     |
|  - RBAC-aware Navigation & Feature Flags                     |
+-------------------------------|------------------------------+
                                |
                                v
+--------------------------------------------------------------+
|                   Frontend State / Providers                  |
|  - Context7/Workflow Context (mission, cadence, lead,        |
|    workflow, guidelines, generated personas)                 |
|  - Licensing & RBAC Guard (Viewer/Builder/Admin)             |
|  - Draft Persistence (localStorage / backend draft API)      |
+-------------------------------|------------------------------+
                                |
                                v
+--------------------------------------------------------------+
|                         Backend APIs                         |
|  REST:                                                        |
|    /meta/agents/generate    -> Agent Meta Agent              |
|    /meta/teams/validate     -> Team Meta Agent               |
|    /teams/deploy            -> Team deployment pipeline      |
|    /feature-flags           -> Licensing checks              |
|  Webhooks:                                                     |
|    Meta agent status events (optional)                       |
+-------------------------------|------------------------------+
                                |
                                v
+--------------------------------------------------------------+
|                        Meta Agents Layer                     |
|  - Agent Meta Agent                                           |
|      * Consumes mission/role intents, guardrails              |
|      * Produces personas (capabilities, tools, safety rules)  |
|  - Team Meta Agent                                            |
|      * Validates roster, cadence, workflow                    |
|      * Generates NATS topology, compliance checklist          |
|  - Hidden Platform Guardrails applied across both             |
+-------------------------------|------------------------------+
                                |
                                v
+--------------------------------------------------------------+
|                        Core Services                         |
|  - Agent Factory (task.start listener, persona instantiation) |
|  - Scheduler (cron/event triggers for recurring teams)        |
|  - MCP Tool Registry (enhanced_web_search, file_system, etc.) |
|  - Feature Flag Service (tier enforcement)                    |
|  - RBAC Service (roles & permissions)                         |
+-------------------------------|------------------------------+
                                |
                                v
+--------------------------------------------------------------+
|                     Messaging / Data Plane                   |
|  - NATS JetStream (team channels, coordination topics)        |
|  - Postgres (teams, personas, guardrails, runs)               |
|  - Object Storage (playbooks, exports)                        |
+--------------------------------------------------------------+
```

