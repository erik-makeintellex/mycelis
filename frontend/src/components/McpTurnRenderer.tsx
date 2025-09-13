/**
 * MCP Turn Renderer Components
 * Individual components for rendering different MCP turn types
 */

import React from 'react';
import { 
  UserIcon, 
  CpuChipIcon, 
  CodeBracketIcon, 
  DocumentTextIcon 
} from '@heroicons/react/24/outline';
import { McpTurn } from '../utils/mockMcpData';

interface TurnRendererProps {
  turn: McpTurn;
}

export const UserTurnRenderer: React.FC<TurnRendererProps> = ({ turn }) => {
  return (
    <div className="flex items-start gap-3">
      <div className="flex-shrink-0 w-8 h-8 rounded-full bg-blue-electric flex items-center justify-center">
        <UserIcon className="w-4 h-4 text-navy-deep" style={{width: '1rem', height: '1rem'}} />
      </div>
      <div className="flex-1 card">
        <div className="flex items-center gap-2 mb-2">
          <span className="text-blue-electric font-semibold">User</span>
          <span className="text-xs text-secondary opacity-75">
            {new Date(turn.timestamp).toLocaleTimeString()}
          </span>
        </div>
        <p className="text-primary text-sm leading-relaxed">{turn.content}</p>
      </div>
    </div>
  );
};

export const AssistantTurnRenderer: React.FC<TurnRendererProps> = ({ turn }) => {
  return (
    <div className="flex items-start gap-3">
      <div className="flex-shrink-0 w-8 h-8 rounded-full bg-navy-medium border border-blue-electric flex items-center justify-center">
        <CpuChipIcon className="w-4 h-4 text-blue-electric" style={{width: '1rem', height: '1rem'}} />
      </div>
      <div className="flex-1 card">
        <div className="flex items-center gap-2 mb-2">
          <span className="text-primary font-semibold">
            {turn.agent || 'Assistant'}
          </span>
          <span className="text-xs text-secondary opacity-75">
            {new Date(turn.timestamp).toLocaleTimeString()}
          </span>
        </div>
        <p className="text-secondary text-sm leading-relaxed mb-3">{turn.content}</p>
        
        {turn.metadata?.internal_monologue && (
          <div className="bg-navy-deep bg-opacity-50 p-3 rounded-lg border-l-2 border-blue-electric border-opacity-30">
            <div className="flex items-center gap-1 mb-1">
              <span className="text-xs text-blue-electric opacity-75">Internal Monologue:</span>
            </div>
            <p className="text-xs text-secondary italic opacity-90">
              {turn.metadata.internal_monologue}
            </p>
          </div>
        )}
      </div>
    </div>
  );
};

export const ToolCodeTurnRenderer: React.FC<TurnRendererProps> = ({ turn }) => {
  return (
    <div className="flex items-start gap-3">
      <div className="flex-shrink-0 w-8 h-8 rounded-full bg-navy-deep border border-blue-electric flex items-center justify-center">
        <CodeBracketIcon className="w-4 h-4 text-blue-electric" style={{width: '1rem', height: '1rem'}} />
      </div>
      <div className="flex-1 card">
        <div className="flex items-center gap-2 mb-2">
          <span className="text-primary font-semibold">
            {turn.agent} → Tool Execution
          </span>
          <span className="text-xs text-secondary opacity-75">
            {new Date(turn.timestamp).toLocaleTimeString()}
          </span>
          {turn.metadata?.tool_name && (
            <span className="px-2 py-1 bg-blue-electric bg-opacity-20 text-blue-electric text-xs rounded border border-blue-electric border-opacity-30">
              {turn.metadata.tool_name}
            </span>
          )}
        </div>
        <div className="bg-navy-deep p-4 rounded-lg font-mono text-sm">
          <pre className="text-primary whitespace-pre-wrap overflow-x-auto">
            {turn.content}
          </pre>
        </div>
      </div>
    </div>
  );
};

export const ToolOutputTurnRenderer: React.FC<TurnRendererProps> = ({ turn }) => {
  return (
    <div className="flex items-start gap-3">
      <div className="flex-shrink-0 w-8 h-8 rounded-full bg-green-500 bg-opacity-20 border border-green-500 border-opacity-30 flex items-center justify-center">
        <DocumentTextIcon className="w-4 h-4 text-green-400" style={{width: '1rem', height: '1rem'}} />
      </div>
      <div className="flex-1 card">
        <div className="flex items-center gap-2 mb-2">
          <span className="text-primary font-semibold">
            Tool Output → {turn.agent}
          </span>
          <span className="text-xs text-secondary opacity-75">
            {new Date(turn.timestamp).toLocaleTimeString()}
          </span>
          {turn.metadata?.tool_name && (
            <span className="px-2 py-1 bg-green-500 bg-opacity-20 text-green-400 text-xs rounded border border-green-500 border-opacity-30">
              {turn.metadata.tool_name}
            </span>
          )}
        </div>
        
        <div className="bg-navy-deep bg-opacity-50 p-4 rounded-lg">
          <pre className="text-secondary text-sm whitespace-pre-wrap overflow-x-auto font-mono">
            {turn.content}
          </pre>
        </div>

        {/* Metadata indicators */}
        <div className="flex items-center gap-3 mt-3 text-xs">
          {turn.metadata?.confidence && (
            <div className="flex items-center gap-1">
              <span className="text-secondary opacity-75">Confidence:</span>
              <span className="text-green-400">{Math.round(turn.metadata.confidence * 100)}%</span>
            </div>
          )}
          {turn.metadata?.sources_count && (
            <div className="flex items-center gap-1">
              <span className="text-secondary opacity-75">Sources:</span>
              <span className="text-blue-electric">{turn.metadata.sources_count}</span>
            </div>
          )}
          {turn.metadata?.word_count && (
            <div className="flex items-center gap-1">
              <span className="text-secondary opacity-75">Words:</span>
              <span className="text-secondary">{turn.metadata.word_count}</span>
            </div>
          )}
        </div>
      </div>
    </div>
  );
};

export const McpTurnRenderer: React.FC<TurnRendererProps> = ({ turn }) => {
  switch (turn.type) {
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
        <div className="card">
          <p className="text-secondary">Unknown turn type: {turn.type}</p>
        </div>
      );
  }
};