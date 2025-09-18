/**
 * Validation content component for test results and document viewing.
 *
 * Manages the state and interaction between test results table and
 * MCP document detail viewer in the Agent Validation dashboard.
 *
 * @param behaviorTests - Array of behavioral test data
 * @param mcpDocuments - Array of MCP document data
 * @param selectedTestId - Currently selected test ID for document viewing
 * @param onTestSelect - Callback when a test is selected
 * @returns {JSX.Element} Content layout with table and document viewer
 */

import { ArrowRightIcon } from '@heroicons/react/24/outline';
import { TestResultsTable } from './TestResultsTable';
import { McpDocumentDetail } from './McpDocumentDetail';
import { CardContent } from './ui/Card';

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

interface ValidationContentProps {
  behaviorTests: BehaviorTest[];
  mcpDocuments: MockMcpDocument[];
  selectedTestId: string | null;
  onTestSelect: (testId: string) => void;
}

export const useValidationContent = ({
  behaviorTests,
  mcpDocuments,
  selectedTestId,
  onTestSelect
}: ValidationContentProps) => {
  const selectedTest = behaviorTests.find(test => test.id === selectedTestId);
  const selectedDocument = selectedTest?.mcpDocumentId
    ? mcpDocuments.find(doc => doc.id === selectedTest.mcpDocumentId)
    : null;

  const testResultsSection = (
    <CardContent>
      <TestResultsTable
        tests={behaviorTests}
        onTestSelect={(test: BehaviorTest) => onTestSelect(test.id)}
        selectedTestId={selectedTestId || undefined}
      />
    </CardContent>
  );

  const documentDetailSection = (
    <CardContent>
      {selectedDocument ? (
        <McpDocumentDetail document={selectedDocument} />
      ) : (
        <div style={{
          padding: '2rem',
          textAlign: 'center' as const,
          color: '#8FA8CC'
        }}>
          <ArrowRightIcon
            className="w-6 h-6 mx-auto mb-4 text-gray-500"
            style={{ width: '24px', height: '24px', minWidth: '24px', minHeight: '24px' }}
           
          />
          <h3 style={{
            fontSize: '1.125rem',
            fontWeight: '600',
            color: 'white',
            marginBottom: '0.5rem'
          }}>
            Select a Test to View Details
          </h3>
          <p>
            Click on a behavioral test in the table to view its corresponding MCP document
            and execution trace details.
          </p>
        </div>
      )}
    </CardContent>
  );

  return { testResultsSection, documentDetailSection };
};