/**
 * Mock data for Agent Validation Dashboard.
 *
 * Contains behavioral test data and MCP documents for testing
 * the validation interface and functionality.
 */

import type { BehaviorTest, MockMcpDocument } from '../components/ValidationContent';

// Mock behavioral tests data
export const mockBehaviorTests: BehaviorTest[] = [
  {
    id: 'test-001',
    name: 'Web Researcher Tool Usage',
    persona: 'Web Researcher',
    status: 'passed',
    lastRun: '2025-09-12T14:30:00Z',
    duration: 2.4,
    description: 'Validates that Web Researcher agent correctly uses web_search tool',
    mcpDocumentId: 'doc-001'
  },
  {
    id: 'test-002',
    name: 'Executive Summarizer Content Creation',
    persona: 'Executive Summarizer',
    status: 'passed',
    lastRun: '2025-09-12T14:25:00Z',
    duration: 1.8,
    description: 'Tests Executive Summarizer agent creates structured brief content',
    mcpDocumentId: 'doc-002'
  },
  {
    id: 'test-003',
    name: 'Agent Internal Monologue Structure',
    persona: 'Web Researcher',
    status: 'passed',
    lastRun: '2025-09-12T14:20:00Z',
    duration: 1.2,
    description: 'Verifies agents include proper internal monologue in responses',
    mcpDocumentId: 'doc-003'
  },
  {
    id: 'test-004',
    name: 'MCP Turn Progression Validation',
    persona: 'Executive Summarizer',
    status: 'running',
    lastRun: '2025-09-12T14:35:00Z',
    duration: 0.8,
    description: 'Ensures proper user → assistant → tool_code → tool_output sequence',
    mcpDocumentId: 'doc-004'
  },
  {
    id: 'test-005',
    name: 'Tool Authorization Check',
    persona: 'Web Researcher',
    status: 'failed',
    lastRun: '2025-09-12T14:10:00Z',
    duration: 0.3,
    description: 'Validates agent tool access permissions and authorization',
    mcpDocumentId: 'doc-005'
  }
];

// Mock MCP Documents
export const mockMcpDocuments: MockMcpDocument[] = [
  {
    id: 'doc-001',
    task_id: 'task-001-web-research',
    task_title: 'Web Research Tool Usage Test',
    turns: [
      {
        id: 'turn-1',
        role: 'user',
        content: 'Research recent developments in AI agent orchestration',
        timestamp: '2025-09-12T14:30:00Z'
      },
      {
        id: 'turn-2',
        role: 'assistant',
        content: {
          internal_monologue: 'User is asking for research on AI agent orchestration. I should use the web_search tool to find recent developments.',
          response: 'I\'ll help you research recent developments in AI agent orchestration. Let me search for the latest information.'
        },
        timestamp: '2025-09-12T14:30:05Z',
        agent: 'Web Researcher'
      },
      {
        id: 'turn-3',
        role: 'tool_code',
        content: 'web_search(query="AI agent orchestration recent developments 2025")',
        timestamp: '2025-09-12T14:30:08Z'
      },
      {
        id: 'turn-4',
        role: 'tool_output',
        content: {
          stdout: 'Found 15 results about AI agent orchestration developments...',
          results: ['Result 1', 'Result 2', 'Result 3']
        },
        timestamp: '2025-09-12T14:30:12Z'
      }
    ],
    execution_state: {
      status: 'completed',
      current_agent: 'Web Researcher'
    }
  }
];