# NATS Subject Hierarchy

## Domain-Based Architecture

The MYCELIS platform uses domain-based subject hierarchies to separate different environments:

- **Application Domain**: `mycelis-app.*` - For Docker Compose application services
- **Development Domain**: `mycelis-dev.*` - For local development agents
- **Testing Domain**: `mycelis-test.*` - For test environments

## Application Domain Subjects (`mycelis-app.*`)

### Agent Lifecycle & Status
- `mycelis-app.agents.lifecycle.spawn`: Published by Architect to request a new agent.
- `mycelis-app.agents.lifecycle.ready`: Published by a new agent to signal it's online and connected.
- `mycelis-app.agents.status.{agent_id}`: Durable stream for an agent's real-time status updates.

### Work Coordination & Tasking
- `mycelis-app.work.request.broadcast`: For broadcasted work requests.
- `mycelis-app.work.request.targeted.{agent_id}`: For direct work assignments.
- `mycelis-app.work.handoff.{source_agent_id}.{target_agent_id}`: To formally hand off a completed artifact.

### Quality & Review
- `mycelis-app.quality.review.request`: Published to request a review from a QA agent.
- `mycelis-app.quality.review.response.{requesting_agent_id}`: For the QA agent's feedback.

### Architect & Escalation
- `mycelis-app.architect.escalation.decision`: For agents to escalate critical decisions.
- `mycelis-app.architect.report.progress`: For the Architect to broadcast overall progress.

## Development Domain Subjects (`mycelis-dev.*`)

Development agents use the same hierarchy but with the `mycelis-dev` prefix for complete isolation from the application environment.

## Message Format Standards

All NATS messages must follow this envelope format:

```json
{
  "message_id": "uuid-v4",
  "timestamp": "ISO-8601",
  "sender_id": "agent_id",
  "message_type": "MESSAGE_TYPE",
  "payload": {}
}
```

## Subject Naming Conventions

- Use lowercase with dot notation
- Include agent_id where message is targeted to specific agent
- Use descriptive action verbs (spawn, ready, request, response, escalate, report)
- Maintain consistent hierarchy: `domain.action.target`

## Security & Access Control

- All agents must authenticate with NATS using unique credentials
- Messages contain sender verification through digital signatures
- Sensitive data in payloads must be encrypted at rest
- Access control lists restrict which agents can publish/subscribe to specific subjects

## Message Persistence & Durability

- Status streams (`agents.status.*`) are durable with 24-hour retention
- Request/response pairs have 1-hour timeout with automatic cleanup
- Critical escalations and progress reports are persisted permanently
- Work handoff messages include delivery confirmation requirements