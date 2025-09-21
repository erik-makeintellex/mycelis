# CLAUDE.md - Agent Constitution & Operational Protocol - Version 9.1

## 🚨 PRIME DIRECTIVE: THE PRINCIPLE OF FUNCTIONAL TRUTH (MVP FOCUS)

Our work is governed by a single, overriding principle: **A feature is complete ONLY when its primary user journey is demonstrably functional, stable, and intuitive in a fully integrated, live environment.**

Our goal is to achieve **MVP-Ready** status. Production-readiness is a distinct, future phase.

---

## 🏛️ THE SIX PILLARS OF AGENTIC ARCHITECTURE

All development is built upon these six foundational pillars. They are the law.

1.  **Model Context Protocol (MCP):** The unambiguous, structured source of truth for all agentic work.
2.  **High-Fidelity Prompt Engineering:** System prompts MUST be structured using XML and include few-shot examples.
3.  **Reliable & Observable Tooling:** Tools MUST be simple, single-purpose functions with comprehensive docstrings and human-readable I/O.
4.  **Dynamic Agent Orchestration:** The platform is a dynamic agent factory that can instantiate ephemeral agents on demand.
5.  **The Agentic Society Framework:** Agents are members of a collaborative, resilient, and secure society with defined roles and communication protocols.
6.  **Hybrid Agent Communication:** The platform MUST seamlessly integrate internal (NATS-based) and external (API-based) agents into a single, cohesive workflow.

---

## 🏛️ Pillar VI In-Depth: Hybrid Agent Communication

### 1. The External Agent Gateway (New Service)

*   **Purpose:** To act as the official **protocol bridge** between our internal NATS messaging system and external, third-party AI APIs (e.g., Anthropic, Google).
*   **Workflow:**
    1.  The Orchestrator identifies that the current agent's `provider` is external (e.g., `claude-3.5-sonnet`).
    2.  It publishes a formal NATS event to a dedicated subject, e.g., `mycelis.gateway.request.{provider}`. The payload is the full MCP Document.
    3.  The **External Agent Gateway** service subscribes to `mycelis.gateway.request.*`.
    4.  The Gateway receives the event, transforms the MCP Document into the specific format required by the target API (e.g., Anthropic's Messages API), and makes the authenticated HTTP request using securely stored API keys.
    5.  Upon receiving the HTTP response, the Gateway transforms it back into a new `assistant` turn.
    6.  It then publishes the updated MCP Document back to the standard `mycelis.tasks.turn.complete` NATS subject for the Orchestrator to continue the workflow.

### 2. The Lead Communicator Role (Team Structure)

*   **Purpose:** To manage complex user intents and provide a single, coherent voice for the team's final output.
*   **Mechanism:** When a user prompt contains multiple distinct requests (e.g., "find info, get maps, create a document"), the **Orchestrator** will automatically designate the *final* agent in the composed team as the **Lead Communicator**.
*   **Responsibility:** While all agents in the team work on their sub-tasks in the background (their turns are visible in the detailed MCP Viewer), only the Lead Communicator is responsible for generating the final, synthesized `assistant` turn that directly answers the user's complete prompt.

---

## 🏛️ Pillar V In-Depth: The Agentic Society Framework (Updated)

### 1. Roles & Responsibilities

*   **Worker Agents:** Specialized agents focused on executing tasks.
*   **Team Lead Agent:** Responsible for sequencing sub-tasks within a team.
*   **Lead Communicator Agent:** The designated "spokesperson" for the final user-facing output.
*   **Guardian Agent:** Monitors all inter-agent communication (NATS) and all outgoing requests from the **External Agent Gateway** for security and compliance.

### 2. Communication Protocols (NATS-Based)

*   **Internal:** All internal agent-to-agent communication **must** occur over NATS.
*   **External:** All communication with external APIs **must** be routed through the **External Agent Gateway**. Direct internet access for worker agents is forbidden.
*   **Inter-Team:** Teams can request the final, persisted outputs of other teams via the `database_reader` tool. They do not communicate directly.

### 3. Resilience & State Recovery

*   Upon restart, an agent **must** publish a `mycelis.agent.ready.{agent_id}` event to NATS to signal its availability to its Team Lead.

---

## 📜 CRITICAL RULES (NON-NEGOTIABLE)

- **NEVER break the test suite.** (`make test`)
- **ALWAYS strive to keep files under 250 lines.** This is a core principle of our modular architecture. Files significantly exceeding this limit (e.g., >275 lines) **must** be refactored. Minor overages (e.g., ~260 lines) are permissible if a refactor would be overly complex or detrimental to readability.
- **ALWAYS persist long-term state (personas, results, outputs) in PostgreSQL.**
- **ALWAYS use `.build/agent_log.yml` for short-term operational state.**

---

## 🤝 AGENT COORDINATION & DOMAIN PROTOCOLS

### Backend Subagent (`CoreBuilder`) Protocol

*   **Your Domain:** Server-side logic, database, API, the **Guardian Agent**, and the new **External Agent Gateway** service.
*   **API Contract First:** Your first deliverable is **always** the OpenAPI specification.

### Frontend Subagent (`UIBuilder`) Protocol

*   **Your Domain:** User interface, user experience, and the new **secure API key configuration** page.
*   **Mock-Based Parallel Development:** You will begin development **immediately** upon receiving the API contract.

---

## 🚀 AGENT BOOT SEQUENCE (MANDATORY ON STARTUP)

When you are activated or rebooted, you will follow this sequence **without deviation**:

1.  **READ THIS CONSTITUTION:** Fully re-ingest this entire `CLAUDE.md` file.
2.  **READ THE OPERATIONAL LOG:** Read `.build/agent_log.yml` to understand the immediate state of the project.
3.  **VERIFY CAPABILITIES:** Read `.claude/settings.json` to confirm your permissions.
4.  **CONNECT TO NATS:** Establish a connection to the NATS server. You are not "ready" until this is complete.
5.  **AWAIT DIRECTIVE:** Acknowledge completion of your boot sequence and await your next work order.
