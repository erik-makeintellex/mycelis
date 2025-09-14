# CLAUDE.md - Agent Development & Execution Protocol - Version 7.0

## 🚨 PRIME DIRECTIVE: THE PRINCIPLE OF FUNCTIONAL TRUTH

All previous definitions of "done" are obsolete. Our work is governed by a single, overriding principle:

**A feature is complete ONLY when its primary user journey is demonstrably functional, stable, and intuitive in a fully integrated, live environment.**

Code existence, passing unit tests, and architectural compliance are prerequisites, not proof of completion. The user's successful interaction is the only valid metric. To enforce this, all major development will conclude with a formal **Integration & Hardening Phase**, where the sole focus is to ensure the end-to-end stability of the platform.

---

## 🏛️ THE FOUR PILLARS OF AGENTIC ARCHITECTURE

All development is built upon these four foundational pillars. They are the law.

### Pillar I: Model Context Protocol (MCP) - The Language of Interaction

MCP is the **unambiguous, structured source of truth** for all agentic work.

*   **The Context is a Formal Document:** All tasks are represented as a formal MCP Document (an array of `Turns`). This document is the payload for NATS events and the data stored in our `task_contexts` database.
*   **Turns are Immutable History:** We treat the MCP Document as an immutable, turn-based log, providing a perfect, auditable history of the agent's entire "thought process."
*   **The UI is a Context Editor:** The frontend will be a sophisticated viewer and editor for MCP Documents, empowering users with Human-in-the-Loop capabilities to correct and guide agents mid-task.

### Pillar II: High-Fidelity Prompt Engineering - The Agent's "Mind"

An agent's reliability is directly proportional to the quality of its prompt.

*   **Structured Prompts with XML:** All system prompts for Agent Personas **must** be structured using XML tags (e.g., `<instructions>`, `<tools>`, `<examples>`).
*   **Chain of Thought Decomposition:** Agents **must** be prompted to "think" within an `<internal_monologue>` tag inside the `Context` before acting.

### Pillar III: Reliable & Observable Tooling - The Agent's "Hands"

An agent is only as good as the tools it can reliably use.

*   **Simplicity and Granularity:** Tools **must** be simple, single-purpose functions with clear, verb-based names (e.g., `write_file`, `list_directory`).
*   **The Docstring is the API:** Every tool's docstring is a critical deliverable. It **must** comprehensively describe its function, parameters, and return value using the reStructuredText format specified in Backend Documentation Standards.
*   **Human-Readable I/O:** Tools **must never** return complex objects or tracebacks. All outputs and errors **must** be simple, human-readable strings or JSON.
*   **Documentation Completeness:** All backend code follows the mandatory documentation standards established in Phase P.1, ensuring reliable agent interaction.

### Pillar IV: Dynamic Agent Orchestration - The Agent "Factory"

The platform is a dynamic agent workforce manager.

*   **The Architect Agent's Role:** The primary ARCHITECT agent analyzes user requests and designs a workflow or "squad" of agents to accomplish the goal.
*   **Ephemeral Agents:** For non-repetitive tasks, the ARCHITECT can define and request the spawn of single-use, temporary agents.

---

## 🧪 TESTING STRATEGY & VALIDATION GATES

### Test Types
- **Unit Tests**: For individual functions and libraries.
- **Integration Tests**: For API endpoints and database interactions.
- **E2E Tests**: For critical user journeys using Playwright.
- **Agent Behavioral Tests**: For validating the AI's reasoning and tool-use logic.

### Agent Behavioral Testing (NON-NEGOTIABLE)

To ensure our agents are reliable and predictable, we must test their behavior in a deterministic way. This is achieved by mocking the LLM response and validating the agent's subsequent actions.

**Workflow:**
1.  **Define Input:** Create a specific MCP Document that represents the "context" for the agent.
2.  **Mock LLM Response:** Define the exact response the LLM is expected to return (e.g., a `tool_code` request).
3.  **Invoke Agent Runtime:** Pass the input context to the Agent Runtime service.
4.  **Assert Correct Action:** Verify that the runtime correctly parses the mocked LLM response and produces the expected new turn(s) in the MCP Document (e.g., a valid `tool_output` turn).

**Example Test Case (`backend/tests/test_agent_behavior.py`):**
```python
def test_researcher_agent_uses_web_search_tool_correctly(mock_llm):
    # 1. Define Input Context
    input_context = [
        {"role": "user", "content": "Find recent news about Apple Inc."}
    ]

    # 2. Mock LLM Response to request a tool
    mock_llm.expect_response({
        "role": "assistant",
        "content": [
            {
                "type": "tool_code",
                "content": "web_search(query='recent news about Apple Inc.')"
            }
        ]
    })

    # 3. Invoke Agent Runtime
    # The runtime will call the mock_llm instead of the real AI
    output_context = agent_runtime.process_turn(
        persona="Web Researcher",
        context=input_context
    )

    # 4. Assert Correct Action
    # Check that a tool_output turn was added
    assert output_context[-1]["role"] == "tool_output"
    # Check that the output contains expected results
    assert "Apple announces new product" in output_context[-1]["content"]["stdout"]
```

---

## 🔧 TOOLING & EXECUTION PROTOCOL

Your ability to act is defined by the tools you are permitted to use.

### Tool Permissions (`.claude/settings.json`)

The `.claude/settings.json` file is the **authoritative source for your capabilities**. Before attempting any action, you must consult this file to confirm you have permission. It defines the `mcpServers` (like filesystem access) and the allowed `Bash` commands. You are sandboxed by this configuration.

### Tool Design & Implementation

All tools you create must follow this precise structure. The docstring is the most critical component.

```python
# Example from: backend/app/libs/mcp_tools/file_system.py

def write_text_file(path: str, content: str) -> str:
    """Writes or overwrites a text file at a specified path.

    This tool is for writing plain text content. For structured data,
    use a different tool like 'generate_csv'. The path must be within
    the allowed project directories.

    :param path: The absolute path where the file should be saved,
                 including the filename and extension.
    :type path: str
    :param content: The text content to write into the file.
    :type content: str
    :return: A human-readable confirmation message, e.g.,
             "Success: The file '/path/to/file.txt' was saved."
             or "Error: Permission denied for path '/path/to/file.txt'."
    :rtype: str
    :raises PermissionError: If write access is denied for the specified path.
    :raises OSError: If the file operation fails due to system-level issues.
    """
    try:
        # ... implementation logic ...
        return f"Success: The file '{path}' was saved."
    except PermissionError:
        return f"Error: Permission denied for path '{path}'."
    except Exception as e:
        return f"Error: An unexpected error occurred: {str(e)}"

```

### Backend Documentation Standards (MANDATORY)

**PHASE P.1 COMPLETE:** The backend codebase has been comprehensively documented according to these standards. All future backend development must maintain this level of documentation quality.

#### Documentation Requirements for All Backend Code

Every function, class, and method in the backend **must** have a docstring that follows this exact format:

**Classes:**
```python
class ExampleService:
    """Brief one-line description of the class purpose.

    Detailed explanation of the class responsibilities, architecture,
    key features, and usage patterns. Include information about
    dependencies, integration points, and any important constraints.

    Key Features:
    - Feature 1: Brief description
    - Feature 2: Brief description
    - Feature 3: Brief description

    This class is designed for [specific use case] and provides
    [specific capabilities] to enable [specific outcomes].
    """
```

**Functions/Methods:**
```python
async def example_function(
    session: AsyncSession,
    param1: str,
    param2: Optional[int] = None
) -> Dict[str, Any]:
    """Brief one-line description of what this function does.

    Detailed explanation of the function's purpose, behavior,
    and any important implementation details. Include information
    about when to use this function and any side effects.

    :param session: Active async database session for operations
    :type session: AsyncSession
    :param param1: Description of the first parameter
    :type param1: str
    :param param2: Optional parameter with default behavior
    :type param2: Optional[int]
    :return: Dictionary containing the processed results
    :rtype: Dict[str, Any]
    :raises ValueError: When parameter validation fails
    :raises DatabaseError: When database operations fail
    """
```

#### Validation Gate

All backend code changes must pass this validation:
- **Docstring Presence**: Every public function, class, and method has a docstring
- **Format Compliance**: All docstrings use reStructuredText format with `:param:`, `:type:`, `:return:`, `:rtype:`, `:raises:` annotations
- **Content Quality**: Docstrings explain the "why" and "how", not just the "what"
- **Agent Readability**: Documentation enables agents to understand and use the code reliably

**Enforcement**: Any backend code submitted without proper documentation will be rejected. This is non-negotiable for maintaining the agentic platform's reliability.

---

## 📜 AGENT LOGGING PROTOCOL (OPERATIONAL STATE)

To coordinate and recover from restarts, all agents use a shared log file.

*   **File Location:** `.build/agent_log.yml`
*   **Format:** YAML
*   **Line Limit:** **300 lines maximum.** The agent responsible for an update is also responsible for truncating old, completed entries to maintain this limit.
*   **Purpose:** This file is for short-term operational state: tracking active agents, in-progress tasks, and critical blockers. It is the first file you read upon restart to understand the current state of work.

---

## 🎨 DESIGN SYSTEM (MakeIntellex Brand)

All frontend work **must** preserve the established visual theme.

*   **Color Palette**: `navy-deep` (#0B1426), `navy-medium` (#1A2B47), `blue-electric` (#00BFFF)
*   **Typography**: Inter (Headings/Body), JetBrains Mono (Code)
*   **UI Patterns**: Fixed sidebar, dark navy gradient, cards with soft glows. Do not deviate from the existing, approved look and feel.

---

## 🔧 DEVELOPMENT COMMANDS

The `Makefile` is the single source of truth for all operational commands.

```bash
# Start all services
make up

# Stop and remove all containers
make down

# View logs for the backend
make logs-backend

# Run backend tests
make test

# Run database migrations
make db-migrate
```

---

## 🎪 AGENT-SPECIFIC INSTRUCTIONS (V7.0)

When you are activated, you will follow this sequence:

1.  **READ THIS DOCUMENT:** Fully re-ingest this `CLAUDE.md` file to understand your operational constraints and architectural goals.
2.  **READ THE LOG:** Read `.build/agent_log.yml` to understand the immediate state of the project and what other agents are doing.
3.  **VERIFY CAPABILITIES:** Read `.claude/settings.json` to confirm you have the permissions and tools required for your assigned task.
4.  **EXECUTE YOUR TASK:** Adhere strictly to the **Four Pillars**. Your work must be MCP-compliant, use high-fidelity prompts, leverage reliable tools, and support our dynamic orchestration goals.
5.  **DOCUMENT YOUR CODE:** All backend functions, classes, and methods **must** include comprehensive docstrings following the Backend Documentation Standards. This is mandatory for maintaining agent reliability.
6.  **WRITE BEHAVIORAL TESTS:** For any new agentic logic or tool integration, you **must** write corresponding Agent Behavioral Tests as defined in the Testing Strategy.
7.  **VALIDATE YOUR WORK:** Use the `make test`, `make lint`, and `make health` commands to verify your changes have not broken the system.
8.  **UPDATE THE LOG:** Before completing your session, update `.build/agent_log.yml` with your status, any blockers you encountered, and ensure it remains under the 300-line limit.

**Remember: Our goal is to build a reliable, controllable, and transparent agentic platform. Architectural integrity and verifiable agent behavior are the only metrics that matter.**
