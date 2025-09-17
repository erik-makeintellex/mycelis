/**
 * MYCELIS Platform - MCP Document Detail Component
 * Renders mock MCP Documents for agent validation testing
 */

import React, { useState } from 'react';
import { MockMcpDocument } from '../pages/AgentValidation';
import { DocumentHeader } from './mcp/DocumentHeader';
import { DocumentTimeline } from './mcp/DocumentTimeline';

interface McpDocumentDetailProps {
  document: MockMcpDocument;
}

export const McpDocumentDetail: React.FC<McpDocumentDetailProps> = ({ document }) => {
  const [showMetadata, setShowMetadata] = useState(false);

  return (
    <div className="space-y-4">
      <DocumentHeader
        document={document}
        showMetadata={showMetadata}
        onToggleMetadata={() => setShowMetadata(!showMetadata)}
      />

      <DocumentTimeline document={document} />
    </div>
  );
};