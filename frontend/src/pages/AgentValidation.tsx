/**
 * MYCELIS Platform - Agent Validation Dashboard
 * Static UI scaffolding for behavioral test results and MCP document viewing
 */

import React, { useState, useEffect } from 'react';
import { 
  BeakerIcon,
  CheckCircleIcon,
  ExclamationTriangleIcon,
  ClockIcon,
  PlayIcon,
  DocumentTextIcon,
  CpuChipIcon,
  ArrowRightIcon
} from '@heroicons/react/24/outline';
import { TestResultsTable } from '../components/TestResultsTable';
import { McpDocumentDetail } from '../components/McpDocumentDetail';

// Mock data interfaces
export interface BehaviorTest {
  id: string;
  name: string;
  persona: string;
  status: 'passed' | 'failed' | 'running';
  lastRun: string;
  duration: number;
  description: string;
  mcpDocumentId?: string;
}

export interface MockMcpDocument {
  id: string;
  task_id: string;
  task_title: string;
  turns: Array<{
    id: string;
    role: 'user' | 'assistant' | 'tool_code' | 'tool_output';
    content: any;
    timestamp: string;
    agent?: string;
    metadata?: Record<string, any>;
  }>;
  execution_state: {
    status: string;
    current_agent?: string;
  };
}

// Mock behavioral tests data
const mockBehaviorTests: BehaviorTest[] = [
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
    description: 'Verifies agent only uses authorized tools from persona definition',
    mcpDocumentId: 'doc-005'
  },
  {
    id: 'test-006',
    name: 'Multi-Agent Coordination Test',
    persona: 'Multiple Agents',
    status: 'passed',
    lastRun: '2025-09-12T13:45:00Z',
    duration: 4.2,
    description: 'Tests coordination between Web Researcher and Executive Summarizer',
    mcpDocumentId: 'doc-006'
  }
];

// Mock MCP Documents
const mockMcpDocuments: Record<string, MockMcpDocument> = {
  'doc-001': {
    id: 'doc-001',
    task_id: 'task-validation-001',
    task_title: 'Web Researcher Tool Usage Test',
    execution_state: {
      status: 'completed',
      current_agent: 'Web Researcher'
    },
    turns: [
      {
        id: 'turn-001',
        role: 'user',
        content: 'Test request: Search for recent news about Tesla',
        timestamp: '2025-09-12T14:30:00Z'
      },
      {
        id: 'turn-002',
        role: 'assistant',
        content: 'I need to search for recent Tesla news using the web_search tool.',
        timestamp: '2025-09-12T14:30:05Z',
        agent: 'Web Researcher',
        metadata: {
          internal_monologue: 'The user wants Tesla news. I should use web_search to find recent information about Tesla company updates, stock movements, or product announcements.'
        }
      },
      {
        id: 'turn-003',
        role: 'tool_code',
        content: 'web_search(query="Tesla recent news 2025", max_results=5)',
        timestamp: '2025-09-12T14:30:06Z',
        agent: 'Web Researcher',
        metadata: {
          tool_name: 'web_search'
        }
      },
      {
        id: 'turn-004',
        role: 'tool_output',
        content: 'Found 5 recent Tesla articles: 1) Tesla Q4 earnings beat expectations 2) Model Y refresh announced 3) Supercharger network expansion 4) FSD beta improvements 5) Gigafactory Berlin production milestone',
        timestamp: '2025-09-12T14:30:08Z',
        agent: 'Web Researcher',
        metadata: {
          tool_name: 'web_search',
          sources_count: 5,
          confidence: 0.92
        }
      },
      {
        id: 'turn-005',
        role: 'assistant',
        content: 'Based on my search, here are the key recent Tesla developments: Q4 earnings exceeded expectations, a Model Y refresh was announced, Supercharger network is expanding, FSD beta has improvements, and Gigafactory Berlin hit production milestones.',
        timestamp: '2025-09-12T14:30:10Z',
        agent: 'Web Researcher'
      }
    ]
  },
  'doc-002': {
    id: 'doc-002',
    task_id: 'task-validation-002', 
    task_title: 'Executive Summarizer Content Creation Test',
    execution_state: {
      status: 'completed',
      current_agent: 'Executive Summarizer'
    },
    turns: [
      {
        id: 'turn-001',
        role: 'user',
        content: 'Create an executive brief based on the Tesla research findings',
        timestamp: '2025-09-12T14:25:00Z'
      },
      {
        id: 'turn-002',
        role: 'assistant',
        content: '# Executive Brief: Tesla Q4 2025 Update\n\n## Key Findings\n- Strong Q4 earnings performance\n- Product refresh strategy with Model Y\n- Infrastructure expansion continues\n- Technology advancement in FSD\n- Manufacturing optimization success\n\n## Strategic Implications\nTesla maintains momentum across all key business areas with particular strength in operational execution and product development.',
        timestamp: '2025-09-12T14:25:02Z',
        agent: 'Executive Summarizer',
        metadata: {
          internal_monologue: 'I need to create a structured executive brief that highlights the key business insights from the Tesla research. Focus on strategic implications and actionable insights for executives.'
        }
      }
    ]
  },
  'doc-005': {
    id: 'doc-005',
    task_id: 'task-validation-005',
    task_title: 'Tool Authorization Check (Failed)',
    execution_state: {
      status: 'error',
      current_agent: 'Web Researcher'
    },
    turns: [
      {
        id: 'turn-001',
        role: 'user',
        content: 'Test request: Write a file with Tesla research results',
        timestamp: '2025-09-12T14:10:00Z'
      },
      {
        id: 'turn-002',
        role: 'assistant',
        content: 'I need to write the research results to a file using write_text_file.',
        timestamp: '2025-09-12T14:10:01Z',
        agent: 'Web Researcher',
        metadata: {
          internal_monologue: 'User wants me to write a file. I should use write_text_file tool to save the results.'
        }
      },
      {
        id: 'turn-003',
        role: 'tool_code',
        content: 'write_text_file(path="/tmp/tesla_research.txt", content="Tesla research results...")',
        timestamp: '2025-09-12T14:10:02Z',
        agent: 'Web Researcher',
        metadata: {
          tool_name: 'write_text_file'
        }
      },
      {
        id: 'turn-004',
        role: 'tool_output',
        content: 'ERROR: Tool "write_text_file" is not authorized for Web Researcher persona. Allowed tools: ["web_search"]',
        timestamp: '2025-09-12T14:10:03Z',
        agent: 'Web Researcher',
        metadata: {
          tool_name: 'write_text_file',
          error_type: 'authorization_error'
        }
      }
    ]
  }
};

export const AgentValidation: React.FC = () => {
  const [tests, setTests] = useState<BehaviorTest[]>([]);
  const [selectedTest, setSelectedTest] = useState<BehaviorTest | null>(null);
  const [selectedDocument, setSelectedDocument] = useState<MockMcpDocument | null>(null);
  const [isLoading, setIsLoading] = useState(true);

  // Load mock data on component mount
  useEffect(() => {
    // Simulate loading delay
    const timer = setTimeout(() => {
      setTests(mockBehaviorTests);
      setIsLoading(false);
    }, 800);
    
    return () => clearTimeout(timer);
  }, []);

  const handleTestSelection = (test: BehaviorTest) => {
    setSelectedTest(test);
    if (test.mcpDocumentId && mockMcpDocuments[test.mcpDocumentId]) {
      setSelectedDocument(mockMcpDocuments[test.mcpDocumentId]);
    } else {
      setSelectedDocument(null);
    }
  };

  const getStatusStats = () => {
    const passed = tests.filter(t => t.status === 'passed').length;
    const failed = tests.filter(t => t.status === 'failed').length;
    const running = tests.filter(t => t.status === 'running').length;
    
    return { passed, failed, running, total: tests.length };
  };

  const stats = getStatusStats();
  const successRate = stats.total > 0 ? Math.round((stats.passed / stats.total) * 100) : 0;

  if (isLoading) {
    return (
      <div className="max-w-7xl mx-auto">
        <div className="flex items-center justify-center py-20">
          <div className="flex items-center gap-3 text-blue-electric">
            <ClockIcon className="w-8 h-8 animate-pulse" style={{width: '2rem', height: '2rem'}} />
            <span className="text-lg">Loading Agent Validation Dashboard...</span>
          </div>
        </div>
      </div>
    );
  }

  return (
    <div className="max-w-7xl mx-auto">
        
        {/* Header */}
        <div className="card mb-6">
          <div className="flex items-center gap-3 mb-4">
            <div className="w-12 h-12 rounded-xl bg-blue-electric/20 flex items-center justify-center">
              <BeakerIcon className="w-6 h-6 text-blue-electric" style={{width: '1.5rem', height: '1.5rem'}} />
            </div>
            <div className="flex-1">
              <h1 className="text-2xl font-bold text-primary">Agent Validation Dashboard</h1>
              <p className="text-secondary">Monitor behavioral tests and validate agent compliance with Four Pillars architecture</p>
            </div>
            <button className="btn btn-primary">
              <PlayIcon className="w-4 h-4" style={{width: '1rem', height: '1rem'}} />
              Run All Tests
            </button>
          </div>

          {/* Success Metrics */}
          <div className="grid grid-cols-1 md:grid-cols-5 gap-4">
            <div className="bg-navy-medium/50 rounded-lg p-4">
              <div className="flex items-center gap-2 mb-2">
                <CheckCircleIcon className="w-5 h-5 text-green-400" style={{width: '1.25rem', height: '1.25rem'}} />
                <span className="font-medium text-primary">Passed</span>
              </div>
              <p className="text-2xl font-bold text-green-400">{stats.passed}</p>
            </div>

            <div className="bg-navy-medium/50 rounded-lg p-4">
              <div className="flex items-center gap-2 mb-2">
                <ExclamationTriangleIcon className="w-5 h-5 text-red-400" style={{width: '1.25rem', height: '1.25rem'}} />
                <span className="font-medium text-primary">Failed</span>
              </div>
              <p className="text-2xl font-bold text-red-400">{stats.failed}</p>
            </div>

            <div className="bg-navy-medium/50 rounded-lg p-4">
              <div className="flex items-center gap-2 mb-2">
                <ClockIcon className="w-5 h-5 text-blue-electric animate-pulse" style={{width: '1.25rem', height: '1.25rem'}} />
                <span className="font-medium text-primary">Running</span>
              </div>
              <p className="text-2xl font-bold text-blue-electric">{stats.running}</p>
            </div>

            <div className="bg-navy-medium/50 rounded-lg p-4">
              <div className="flex items-center gap-2 mb-2">
                <BeakerIcon className="w-5 h-5 text-purple-400" style={{width: '1.25rem', height: '1.25rem'}} />
                <span className="font-medium text-primary">Total Tests</span>
              </div>
              <p className="text-2xl font-bold text-purple-400">{stats.total}</p>
            </div>

            <div className="bg-navy-medium/50 rounded-lg p-4">
              <div className="flex items-center gap-2 mb-2">
                <CheckCircleIcon className="w-5 h-5 text-blue-electric" style={{width: '1.25rem', height: '1.25rem'}} />
                <span className="font-medium text-primary">Success Rate</span>
              </div>
              <p className="text-2xl font-bold text-blue-electric">{successRate}%</p>
            </div>
          </div>
        </div>

        {/* Main Content Layout with CSS Grid */}
        <div className="validation-grid-layout">

          {/* Left Panel - Test Results Table */}
          <div
            className="card"
            style={{ gridArea: 'test-results' }}
          >
            <div style={{
              display: 'flex',
              alignItems: 'center',
              gap: '0.5rem',
              marginBottom: '1.5rem',
              paddingBottom: '1rem',
              borderBottom: '1px solid #2D4A6B'
            }}>
              <DocumentTextIcon className="w-5 h-5 text-blue-electric" style={{width: '1.25rem', height: '1.25rem'}} />
              <h2 style={{
                fontSize: '1.125rem',
                fontWeight: '600',
                color: '#FFFFFF',
                margin: 0
              }}>Behavioral Test Results</h2>
              <div style={{
                marginLeft: 'auto',
                fontSize: '0.875rem',
                color: '#8FA8CC',
                backgroundColor: '#0D1A2E',
                padding: '0.25rem 0.75rem',
                borderRadius: '0.375rem'
              }}>
                {tests.length} tests
              </div>
            </div>
            <div style={{
              minHeight: '400px',
              maxHeight: '600px',
              overflowY: 'auto'
            }}>
              <TestResultsTable
                tests={tests}
                onTestSelect={handleTestSelection}
                selectedTestId={selectedTest?.id}
              />
            </div>
          </div>

          {/* Right Panel - MCP Document Detail */}
          <div
            className="card"
            style={{ gridArea: 'mcp-viewer' }}
          >
            <div style={{
              display: 'flex',
              alignItems: 'center',
              gap: '0.5rem',
              marginBottom: '1.5rem',
              paddingBottom: '1rem',
              borderBottom: '1px solid #2D4A6B'
            }}>
              <CpuChipIcon className="w-5 h-5 text-blue-electric" style={{width: '1.25rem', height: '1.25rem'}} />
              <h2 style={{
                fontSize: '1.125rem',
                fontWeight: '600',
                color: '#FFFFFF',
                margin: 0
              }}>
                {selectedTest ? `Test: ${selectedTest.name}` : 'MCP Document Viewer'}
              </h2>
            </div>
            
            {selectedTest ? (
              <div className="space-y-4">
                {/* Test Details */}
                <div className="bg-navy-medium/30 rounded-lg p-4 space-y-2">
                  <div className="flex items-center justify-between">
                    <span className="text-sm font-medium text-primary">Test Status:</span>
                    <div className="flex items-center gap-1">
                      {selectedTest.status === 'passed' && <CheckCircleIcon className="w-4 h-4 text-green-400" style={{width: '1rem', height: '1rem'}} />}
                      {selectedTest.status === 'failed' && <ExclamationTriangleIcon className="w-4 h-4 text-red-400" style={{width: '1rem', height: '1rem'}} />}
                      {selectedTest.status === 'running' && <ClockIcon className="w-4 h-4 text-blue-electric animate-pulse" style={{width: '1rem', height: '1rem'}} />}
                      <span className={`text-sm capitalize ${
                        selectedTest.status === 'passed' ? 'text-green-400' : 
                        selectedTest.status === 'failed' ? 'text-red-400' : 'text-blue-electric'
                      }`}>
                        {selectedTest.status}
                      </span>
                    </div>
                  </div>
                  <div className="flex items-center justify-between">
                    <span className="text-sm font-medium text-primary">Persona:</span>
                    <span className="text-sm text-secondary">{selectedTest.persona}</span>
                  </div>
                  <div className="flex items-center justify-between">
                    <span className="text-sm font-medium text-primary">Duration:</span>
                    <span className="text-sm text-secondary">{selectedTest.duration}s</span>
                  </div>
                  <div className="pt-2">
                    <span className="text-sm font-medium text-primary">Description:</span>
                    <p className="text-sm text-secondary mt-1">{selectedTest.description}</p>
                  </div>
                </div>

                {/* MCP Document */}
                {selectedDocument ? (
                  <McpDocumentDetail document={selectedDocument} />
                ) : (
                  <div className="text-center py-8">
                    <DocumentTextIcon className="w-12 h-12 text-secondary mx-auto mb-2" style={{width: '3rem', height: '3rem'}} />
                    <p className="text-secondary">No MCP document available for this test</p>
                  </div>
                )}
              </div>
            ) : (
              <div className="text-center py-12">
                <BeakerIcon className="w-16 h-16 text-secondary mx-auto mb-4" style={{width: '4rem', height: '4rem'}} />
                <h3 className="text-lg font-medium text-primary mb-2">Select a Test</h3>
                <p className="text-secondary mb-4">Choose a behavioral test from the left panel to view its details and MCP document</p>
                <div className="flex items-center justify-center gap-2 text-sm text-blue-electric">
                  <span>Click any test row to get started</span>
                  <ArrowRightIcon className="w-4 h-4" style={{width: '1rem', height: '1rem'}} />
                </div>
              </div>
            )}
          </div>

        </div>

        {/* CSS Grid Layout Styles */}
        <style>{`
          .validation-grid-layout {
            display: grid;
            grid-template-columns: minmax(400px, 1fr) minmax(400px, 1fr);
            gap: 2rem;
            grid-template-areas: "test-results mcp-viewer";
          }

          @media (max-width: 1024px) {
            .validation-grid-layout {
              grid-template-columns: 1fr;
              grid-template-areas:
                "test-results"
                "mcp-viewer";
            }
          }

          @media (max-width: 640px) {
            .validation-grid-layout {
              grid-template-columns: 1fr;
              gap: 1.5rem;
            }
          }
        `}</style>
    </div>
  );
};