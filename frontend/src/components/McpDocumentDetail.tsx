/**
 * MYCELIS Platform - MCP Document Detail Component
 * Renders mock MCP Documents for agent validation testing
 */

import React, { useState } from 'react';
import { 
  UserIcon,
  CpuChipIcon,
  CodeBracketIcon,
  DocumentTextIcon,
  EyeIcon,
  EyeSlashIcon,
  InformationCircleIcon
} from '@heroicons/react/24/outline';
import { MockMcpDocument } from '../pages/AgentValidation';

interface McpDocumentDetailProps {
  document: MockMcpDocument;
}

interface TurnRendererProps {
  turn: MockMcpDocument['turns'][0];
}

const UserTurnRenderer: React.FC<TurnRendererProps> = ({ turn }) => {
  return (
    <div className="flex items-start gap-3">
      <div className="flex-shrink-0 w-8 h-8 rounded-full bg-blue-electric flex items-center justify-center">
        <UserIcon className="w-4 h-4 text-navy-deep" style={{width: '1rem', height: '1rem'}} />
      </div>
      <div className="flex-1 bg-navy-medium/30 rounded-lg p-3">
        <div className="flex items-center gap-2 mb-2">
          <span className="text-blue-electric font-semibold text-sm">User</span>
          <span className="text-xs text-secondary opacity-75">
            {new Date(turn.timestamp).toLocaleTimeString()}
          </span>
        </div>
        <p className="text-primary text-sm leading-relaxed">{turn.content}</p>
      </div>
    </div>
  );
};

const AssistantTurnRenderer: React.FC<TurnRendererProps> = ({ turn }) => {
  const [showInternalMonologue, setShowInternalMonologue] = useState(true);
  
  return (
    <div className="flex items-start gap-3">
      <div className="flex-shrink-0 w-8 h-8 rounded-full bg-navy-medium border border-blue-electric flex items-center justify-center">
        <CpuChipIcon className="w-4 h-4 text-blue-electric" style={{width: '1rem', height: '1rem'}} />
      </div>
      <div className="flex-1 bg-navy-medium/30 rounded-lg p-3">
        <div className="flex items-center gap-2 mb-2">
          <span className="text-primary font-semibold text-sm">
            {turn.agent || 'Assistant'}
          </span>
          <span className="text-xs text-secondary opacity-75">
            {new Date(turn.timestamp).toLocaleTimeString()}
          </span>
        </div>
        <p className="text-secondary text-sm leading-relaxed mb-3">{turn.content}</p>
        
        {turn.metadata?.internal_monologue && (
          <div className="space-y-2">
            <button
              onClick={() => setShowInternalMonologue(!showInternalMonologue)}
              className="flex items-center gap-1 text-xs text-blue-electric hover:text-blue-electric/80"
            >
              {showInternalMonologue ? (
                <EyeSlashIcon className="w-3 h-3" style={{width: '0.75rem', height: '0.75rem'}} />
              ) : (
                <EyeIcon className="w-3 h-3" style={{width: '0.75rem', height: '0.75rem'}} />
              )}
              {showInternalMonologue ? 'Hide' : 'Show'} Internal Monologue
            </button>
            
            {showInternalMonologue && (
              <div className="bg-navy-deep/50 p-3 rounded-lg border-l-2 border-blue-electric/30">
                <div className="flex items-center gap-1 mb-1">
                  <span className="text-xs text-blue-electric opacity-75">Internal Monologue:</span>
                </div>
                <p className="text-xs text-secondary italic opacity-90">
                  {turn.metadata.internal_monologue}
                </p>
              </div>
            )}
          </div>
        )}
      </div>
    </div>
  );
};

const ToolCodeTurnRenderer: React.FC<TurnRendererProps> = ({ turn }) => {
  return (
    <div className="flex items-start gap-3">
      <div className="flex-shrink-0 w-8 h-8 rounded-full bg-navy-deep border border-blue-electric flex items-center justify-center">
        <CodeBracketIcon className="w-4 h-4 text-blue-electric" style={{width: '1rem', height: '1rem'}} />
      </div>
      <div className="flex-1 bg-navy-medium/30 rounded-lg p-3">
        <div className="flex items-center gap-2 mb-2">
          <span className="text-primary font-semibold text-sm">
            {turn.agent} → Tool Execution
          </span>
          <span className="text-xs text-secondary opacity-75">
            {new Date(turn.timestamp).toLocaleTimeString()}
          </span>
          {turn.metadata?.tool_name && (
            <span className="px-2 py-1 bg-blue-electric/20 text-blue-electric text-xs rounded border border-blue-electric/30">
              {turn.metadata.tool_name}
            </span>
          )}
        </div>
        <div className="bg-navy-deep p-3 rounded-lg font-mono text-xs">
          <pre className="text-primary whitespace-pre-wrap overflow-x-auto">
            {turn.content}
          </pre>
        </div>
      </div>
    </div>
  );
};

const ToolOutputTurnRenderer: React.FC<TurnRendererProps> = ({ turn }) => {
  const hasError = turn.metadata?.error_type;
  
  return (
    <div className="flex items-start gap-3">
      <div className={`flex-shrink-0 w-8 h-8 rounded-full border flex items-center justify-center ${
        hasError 
          ? 'bg-red-500/20 border-red-500/30' 
          : 'bg-green-500/20 border-green-500/30'
      }`}>
        <DocumentTextIcon className={`w-4 h-4 ${hasError ? 'text-red-400' : 'text-green-400'}`} style={{width: '1rem', height: '1rem'}} />
      </div>
      <div className="flex-1 bg-navy-medium/30 rounded-lg p-3">
        <div className="flex items-center gap-2 mb-2">
          <span className="text-primary font-semibold text-sm">
            Tool Output → {turn.agent}
          </span>
          <span className="text-xs text-secondary opacity-75">
            {new Date(turn.timestamp).toLocaleTimeString()}
          </span>
          {turn.metadata?.tool_name && (
            <span className={`px-2 py-1 text-xs rounded border ${
              hasError
                ? 'bg-red-500/20 text-red-400 border-red-500/30'
                : 'bg-green-500/20 text-green-400 border-green-500/30'
            }`}>
              {turn.metadata.tool_name}
            </span>
          )}
          {hasError && (
            <span className="px-2 py-1 bg-red-500/20 text-red-400 text-xs rounded border border-red-500/30">
              ERROR
            </span>
          )}
        </div>
        
        <div className="bg-navy-deep/50 p-3 rounded-lg">
          <pre className="text-secondary text-xs whitespace-pre-wrap overflow-x-auto font-mono">
            {turn.content}
          </pre>
        </div>

        {/* Metadata indicators */}
        {turn.metadata && Object.keys(turn.metadata).length > 0 && (
          <div className="flex flex-wrap items-center gap-3 mt-3 text-xs">
            {turn.metadata.confidence && (
              <div className="flex items-center gap-1">
                <span className="text-secondary opacity-75">Confidence:</span>
                <span className="text-green-400">{Math.round(turn.metadata.confidence * 100)}%</span>
              </div>
            )}
            {turn.metadata.sources_count && (
              <div className="flex items-center gap-1">
                <span className="text-secondary opacity-75">Sources:</span>
                <span className="text-blue-electric">{turn.metadata.sources_count}</span>
              </div>
            )}
            {turn.metadata.error_type && (
              <div className="flex items-center gap-1">
                <span className="text-secondary opacity-75">Error Type:</span>
                <span className="text-red-400">{turn.metadata.error_type}</span>
              </div>
            )}
          </div>
        )}
      </div>
    </div>
  );
};

const TurnRenderer: React.FC<TurnRendererProps> = ({ turn }) => {
  switch (turn.role) {
    case 'user':
      return <UserTurnRenderer turn={turn} />;
    case 'assistant':
      return <AssistantTurnRenderer turn={turn} />;
    case 'tool_code':
      return <ToolCodeTurnRenderer turn={turn} />;
    case 'tool_output':
      return <ToolOutputTurnRenderer turn={turn} />;
    default:
      return (
        <div className="bg-navy-medium/30 rounded-lg p-3">
          <p className="text-secondary text-sm">Unknown turn type: {turn.role}</p>
        </div>
      );
  }
};

export const McpDocumentDetail: React.FC<McpDocumentDetailProps> = ({ document }) => {
  const [showMetadata, setShowMetadata] = useState(false);

  const getStatusColor = (status: string): string => {
    switch (status) {
      case 'completed':
        return 'text-green-400';
      case 'in_progress':
        return 'text-blue-electric';
      case 'error':
        return 'text-red-400';
      default:
        return 'text-secondary';
    }
  };

  const getStatusText = (status: string): string => {
    switch (status) {
      case 'completed':
        return 'Completed';
      case 'in_progress':
        return 'In Progress';
      case 'error':
        return 'Error';
      default:
        return 'Unknown';
    }
  };

  return (
    <div className="space-y-4">
      {/* Document Header */}
      <div className="bg-navy-medium/30 rounded-lg p-4">
        <div className="flex items-center justify-between mb-2">
          <h3 className="font-medium text-primary text-sm">{document.task_title}</h3>
          <button
            onClick={() => setShowMetadata(!showMetadata)}
            className="text-xs text-blue-electric hover:text-blue-electric/80 flex items-center gap-1"
          >
            <InformationCircleIcon className="w-3 h-3" style={{width: '0.75rem', height: '0.75rem'}} />
            {showMetadata ? 'Hide' : 'Show'} Details
          </button>
        </div>
        
        <div className="flex items-center justify-between text-xs">
          <div className="flex items-center gap-2">
            <span className="text-secondary">Task ID:</span>
            <code className="text-blue-electric font-mono">{document.task_id}</code>
          </div>
          <div className="flex items-center gap-1">
            <span className="text-secondary">Status:</span>
            <span className={getStatusColor(document.execution_state.status)}>
              {getStatusText(document.execution_state.status)}
            </span>
          </div>
        </div>

        {showMetadata && (
          <div className="mt-3 pt-3 border-t border-navy-medium/30 space-y-1 text-xs">
            <div className="flex items-center justify-between">
              <span className="text-secondary">Document ID:</span>
              <code className="text-blue-electric font-mono">{document.id}</code>
            </div>
            <div className="flex items-center justify-between">
              <span className="text-secondary">Total Turns:</span>
              <span className="text-primary">{document.turns.length}</span>
            </div>
            {document.execution_state.current_agent && (
              <div className="flex items-center justify-between">
                <span className="text-secondary">Current Agent:</span>
                <span className="text-primary">{document.execution_state.current_agent}</span>
              </div>
            )}
          </div>
        )}
      </div>

      {/* Turn Timeline */}
      <div className="space-y-4 max-h-[400px] overflow-y-auto">
        {document.turns.length === 0 ? (
          <div className="text-center py-8">
            <DocumentTextIcon className="w-12 h-12 text-secondary mx-auto mb-2" style={{width: '3rem', height: '3rem'}} />
            <p className="text-secondary text-sm">No conversation turns available</p>
          </div>
        ) : (
          document.turns.map((turn, index) => (
            <div key={turn.id} className="relative">
              {/* Step indicator */}
              <div className="mb-2 flex items-center gap-2">
                <span className="text-xs font-medium text-blue-electric bg-blue-electric/10 px-2 py-1 rounded-full">
                  Turn {index + 1}
                </span>
                <span className="text-xs text-secondary">
                  {turn.role.replace('_', ' ')}
                </span>
              </div>

              {/* Turn content */}
              <TurnRenderer turn={turn} />

              {/* Timeline connector */}
              {index < document.turns.length - 1 && (
                <div 
                  className="absolute left-4 w-px h-4 bg-gradient-to-b from-blue-electric/30 to-transparent"
                  style={{ top: '100%' }}
                />
              )}
            </div>
          ))
        )}
      </div>
    </div>
  );
};