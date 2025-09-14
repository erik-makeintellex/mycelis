/**
 * Mock MCP document data for development, testing, and demonstration purposes.
 *
 * Provides realistic sample data that follows the MCP (Model Context Protocol)
 * document structure used by the backend TaskContext model. Enables frontend
 * development and testing without requiring live backend connections while
 * maintaining data structure compatibility.
 *
 * Key Features:
 * - Complete MCP turn sequence examples showing agent workflows
 * - Realistic agent conversation patterns with tool usage demonstrations
 * - Support for all turn types: user, assistant, tool_code, tool_output
 * - Executive briefing workflow examples with web research and summarization
 * - Proper metadata and timestamp structures matching backend schemas
 * - Development-friendly data for UI component testing and validation
 *
 * The mock data supports the Four Pillars architecture by providing examples
 * of proper MCP document structure, agent interactions, and tool execution
 * patterns that match the backend implementation requirements.
 */

export interface McpTurn {
  id: string;
  type: 'user' | 'assistant' | 'tool_code' | 'tool_output';
  timestamp: string;
  agent?: string;
  content: string;
  metadata?: {
    [key: string]: any;
  };
}

export interface McpDocument {
  task_id: string;
  task_metadata: {
    title: string;
    task_type: string;
    created_at: string;
    user_request: string;
  };
  turns: McpTurn[];
  execution_state: {
    current_agent: string;
    current_step: string;
    completion_status: string;
  };
}

export const mockMcpDocument: McpDocument = {
  task_id: "550e8400-e29b-41d4-a716-446655440000",
  task_metadata: {
    title: "Executive Brief: Market Analysis for Q4 2024",
    task_type: "executive_brief",
    created_at: "2024-12-01T10:00:00Z",
    user_request: "Generate an executive brief analyzing market trends for Q4 2024 with focus on tech sector"
  },
  turns: [
    {
      id: "turn-001",
      type: "user",
      timestamp: "2024-12-01T10:00:00Z",
      content: "Generate an executive brief analyzing market trends for Q4 2024 with focus on tech sector",
      metadata: {
        user_id: "user-123"
      }
    },
    {
      id: "turn-002", 
      type: "assistant",
      timestamp: "2024-12-01T10:00:15Z",
      agent: "orchestrator",
      content: "I'll help you create a comprehensive executive brief on Q4 2024 market trends in the tech sector. Let me deploy a research team to gather the latest market data.",
      metadata: {
        internal_monologue: "Need to coordinate researcher and writer agents for this complex analysis"
      }
    },
    {
      id: "turn-003",
      type: "tool_code", 
      timestamp: "2024-12-01T10:01:00Z",
      agent: "researcher",
      content: `web_search({
  "query": "tech sector market trends Q4 2024",
  "sources": ["financial_times", "bloomberg", "techcrunch"],
  "date_range": "2024-10-01 to 2024-12-01"
})`,
      metadata: {
        tool_name: "web_search"
      }
    },
    {
      id: "turn-004",
      type: "tool_output",
      timestamp: "2024-12-01T10:01:30Z", 
      agent: "researcher",
      content: `Search Results:
• Tech stocks up 15% in Q4 2024
• AI sector showing 40% growth
• Cloud computing revenues increased 25%
• Key players: NVIDIA, Microsoft, Google leading growth
• Emerging trend: Edge computing adoption rising 30%`,
      metadata: {
        tool_name: "web_search",
        sources_count: 47,
        confidence: 0.92
      }
    },
    {
      id: "turn-005",
      type: "assistant",
      timestamp: "2024-12-01T10:02:00Z",
      agent: "researcher", 
      content: "Based on my research, I've identified strong growth patterns in the tech sector for Q4 2024. AI and cloud computing are driving significant market gains. Let me pass these findings to the writer for executive brief generation.",
      metadata: {
        internal_monologue: "Strong data points found, ready to synthesize into executive summary"
      }
    },
    {
      id: "turn-006",
      type: "tool_code",
      timestamp: "2024-12-01T10:02:30Z",
      agent: "writer",
      content: `generate_executive_brief({
  "research_data": "Tech sector analysis Q4 2024",
  "format": "executive_summary", 
  "sections": ["key_insights", "market_performance", "recommendations"],
  "length": "2_pages"
})`,
      metadata: {
        tool_name: "generate_executive_brief"
      }
    },
    {
      id: "turn-007",
      type: "tool_output", 
      timestamp: "2024-12-01T10:03:15Z",
      agent: "writer",
      content: `EXECUTIVE BRIEF: Q4 2024 Tech Sector Analysis

KEY INSIGHTS:
• The technology sector demonstrated robust performance in Q4 2024
• AI-driven companies led market gains with 40% average growth
• Cloud infrastructure investments continue to drive revenue expansion

MARKET PERFORMANCE:
• Overall tech sector up 15% for the quarter
• Leading performers: AI/ML companies, cloud providers
• Emerging opportunities in edge computing technologies

STRATEGIC RECOMMENDATIONS:
• Consider increased allocation to AI-focused investments
• Monitor edge computing adoption trends for Q1 2025 opportunities
• Maintain strong positions in established cloud platforms`,
      metadata: {
        tool_name: "generate_executive_brief",
        word_count: 145,
        confidence: 0.95
      }
    },
    {
      id: "turn-008",
      type: "assistant",
      timestamp: "2024-12-01T10:03:45Z",
      agent: "writer",
      content: "I've completed the executive brief based on the research findings. The document provides a comprehensive analysis of Q4 2024 tech sector performance with actionable strategic recommendations.",
      metadata: {
        task_completion: true,
        deliverables: ["executive_brief_document"]
      }
    }
  ],
  execution_state: {
    current_agent: "completed",
    current_step: "final_review", 
    completion_status: "completed"
  }
};

export const additionalMockTurns: McpTurn[] = [
  {
    id: "turn-009",
    type: "user",
    timestamp: "2024-12-01T10:04:00Z",
    content: "Can you add more detail about regulatory impacts on the tech sector?",
    metadata: {
      user_id: "user-123"
    }
  },
  {
    id: "turn-010",
    type: "assistant", 
    timestamp: "2024-12-01T10:04:15Z",
    agent: "researcher",
    content: "I'll research the latest regulatory developments affecting the tech sector and update the brief accordingly.",
    metadata: {
      internal_monologue: "Need to search for recent regulatory changes and policy impacts"
    }
  }
];