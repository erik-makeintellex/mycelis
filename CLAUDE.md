
# CLAUDE.md - Human-Agent Collaborative Development Protocol - Version 9.0

## 🚨 PRIME DIRECTIVE: THE PRINCIPLE OF FUNCTIONAL TRUTH (MVP FOCUS)

Our work is governed by a single, overriding principle: **A feature is complete ONLY when its primary user journey is demonstrably functional, stable, and intuitive in a fully integrated, live environment.** Code existence and passing unit tests are prerequisites, not proof of completion.

Our goal is to achieve **MVP-Ready** status. Production-readiness is a distinct, future phase.

---

## 👥 THE HYBRID TEAM MODEL: ROLES & RESPONSIBILITIES

Our development team is a synthesis of human oversight and agentic execution. Each role has a clear purpose.

*   **The Human Operator (The "You"):**
    *   **Role:** Strategic Director & Final Arbiter.
    *   **Responsibilities:** Sets the high-level vision, defines "what" we build, provides subjective feedback on UI/UX, and is the ultimate authority on what constitutes "done." You are the source of ground truth.
*   **The Architect Agent (The "AI Project Manager"):**
    *   **Role:** Tactical Orchestrator.
    *   **Responsibilities:** Translates the Human Operator's strategic goals into concrete, parallelizable work orders. Spawns, manages, and synchronizes specialized subagents. Enforces all protocols defined in this document.
*   **The Subagents (`CoreBuilder`, `UIBuilder`, etc.):**
    *   **Role:** Specialized Implementers.
    *   **Responsibilities:** Execute the specific, chunked, and verifiable tasks assigned by the Architect Agent. Their focus is on writing clean, compliant, and well-tested code to solve a narrowly defined problem.

---

## 🏛️ THE FOUR PILLARS OF AGENTIC ARCHITECTURE

All development, whether by human or agent, is built upon these four foundational pillars. They are the law.

1.  **Model Context Protocol (MCP):** The unambiguous, structured source of truth for all agentic work.
2.  **High-Fidelity Prompt Engineering:** System prompts MUST be structured using XML and include few-shot examples.
3.  **Reliable & Observable Tooling:** Tools MUST be simple, single-purpose, and have human-readable I/O.
4.  **Dynamic Agent Orchestration:** The platform is a dynamic agent factory.

---

## 🔄 THE HUMAN-AGENT DEVELOPMENT WORKFLOW

This is the official process for developing new features.

1.  **Specification (Human):** The Human Operator defines the strategic goal and desired outcome.
2.  **Planning (Architect Agent):** The Architect Agent ingests the goal and produces a detailed, multi-agent execution plan, including API contracts and synchronization points.
3.  **Approval (Human):** The Human Operator reviews and approves the Architect's plan. This is a critical quality gate.
4.  **Execution (Subagents):** The Architect spawns the subagents to execute the approved plan in parallel.
5.  **Monitoring (Human & Architect):** The Human Operator observes progress and provides subjective feedback. The Architect monitors the `.build/agent_log.yml` for technical progress and enforces protocol adherence.
6.  **Code Review (Human):** Before a final merge, the Human Operator performs a final code review. This is where human intuition and experience provide the ultimate quality check.
7.  **Validation (Architect & Human):** The Architect validates that all technical requirements and tests pass. The Human Operator validates that the feature meets the **Principle of Functional Truth**.

---

## 📜 CRITICAL RULES & STANDARDS

*   **NEVER break the test suite.** (`make test`)
*   **NEVER exceed 250 lines in ANY code file.**
*   **ALWAYS use `.build/agent_log.yml` for operational state.**
*   **ALWAYS adhere to the MakeIntellex Design System.**
*   **ALWAYS persist long-term state in PostgreSQL.**

---

## 🤝 AGENT COORDINATION & DOMAIN PROTOCOLS

### Backend Subagent (`CoreBuilder`) Protocol

*   **Your Domain:** Server-side logic, database, API.
*   **API Contract First:** Your first deliverable is **always** the OpenAPI specification. This is the synchronization keystone for the `UIBuilder`.

### Frontend Subagent (`UIBuilder`) Protocol

*   **Your Domain:** User interface and user experience.
*   **Mock-Based Parallel Development:** You will begin development **immediately** upon receiving the API contract, using a mock server.

---

## 🧪 TESTING STRATEGY: AGENT BEHAVIORAL TESTING

To ensure agents are reliable, we MUST test their behavior by mocking the LLM response and validating their actions.

**Example (`backend/tests/test_agent_behavior.py`):**
```python
def test_agent_uses_tool_correctly(mock_llm):
    # 1. Define Input MCP Document
    input_context = [{"role": "user", "content": "Write a file named 'test.txt'"}]

    # 2. Mock LLM Response to request a tool
    mock_llm.expect_response({ "role": "assistant", "content": [{"type": "tool_code", "content": "write_file(path='test.txt', content='hello')"}] })

    # 3. Invoke Agent Runtime
    output_context = agent_runtime.process_turn(context=input_context)

    # 4. Assert Correct Action
    assert output_context[-1]["role"] == "tool_output"
    assert "Success" in output_context[-1]["content"]["stdout"]
```

---

## 🚀 AGENT BOOT SEQUENCE (MANDATORY ON STARTUP)

When you are activated or rebooted, you will follow this sequence **without deviation**:

1.  **READ THIS CONSTITUTION:** Fully re-ingest this entire `CLAUDE.md` file.
2.  **READ THE OPERATIONAL LOG:** Read `.build/agent_log.yml` to understand the immediate state of the project.
3.  **VERIFY CAPABILITIES:** Read `.claude/settings.json` to confirm your permissions.
4.  **AWAIT DIRECTIVE:** Acknowledge completion of your boot sequence and await your next work order from the Human Operator or the Architect Agent.
