"""
MCP Document and Turn schemas following the Model Context Protocol specification.
"""

from datetime import datetime
from typing import Any, Dict, List, Literal, Optional, Union
from uuid import UUID, uuid4

from pydantic import BaseModel, Field, validator


class MCPTurn(BaseModel):
    """
    A single turn in an MCP conversation following the Model Context Protocol.
    
    Each turn represents either:
    - user: Human input
    - assistant: AI response with optional internal monologue
    - tool_code: Tool invocation request  
    - tool_output: Tool execution result
    """
    
    # Core Turn Properties
    role: Literal["user", "assistant", "tool_code", "tool_output"]
    content: str
    
    # Optional Properties
    timestamp: datetime = Field(default_factory=datetime.utcnow)
    turn_id: str = Field(default_factory=lambda: str(uuid4()))
    
    # Tool-specific Properties
    tool_name: Optional[str] = None
    tool_params: Optional[Dict[str, Any]] = None
    
    # Agent-specific Properties  
    agent_id: Optional[str] = None
    internal_monologue: Optional[str] = None
    
    # Metadata
    metadata: Dict[str, Any] = Field(default_factory=dict)
    
    @validator('tool_name')
    def validate_tool_name_for_tool_turns(cls, v, values):
        """Tool name required for tool_code and tool_output turns."""
        role = values.get('role')
        if role in ['tool_code', 'tool_output'] and not v:
            raise ValueError(f"tool_name required for {role} turns")
        return v
    
    @validator('tool_params')
    def validate_tool_params_for_tool_code(cls, v, values):
        """Tool params should only be present for tool_code turns."""
        role = values.get('role')
        if role == 'tool_code' and v is None:
            v = {}
        elif role != 'tool_code' and v is not None:
            raise ValueError("tool_params only allowed for tool_code turns")
        return v
    
    def __init__(self, **data):
        """Custom init to ensure validation happens after all fields are set."""
        super().__init__(**data)
        # Re-validate tool requirements after init
        if self.role in ['tool_code', 'tool_output'] and not self.tool_name:
            raise ValueError(f"tool_name required for {self.role} turns")
        if self.role != 'tool_code' and self.tool_params is not None:
            raise ValueError("tool_params only allowed for tool_code turns")
    
    class Config:
        json_encoders = {
            datetime: lambda v: v.isoformat(),
            UUID: lambda v: str(v)
        }


class MCPDocument(BaseModel):
    """
    Complete MCP Document representing a conversation/task context.
    
    The document contains an ordered array of turns that represent
    the complete interaction history between humans, agents, and tools.
    """
    
    # Core Document Properties
    turns: List[MCPTurn] = Field(default_factory=list)
    document_id: str = Field(default_factory=lambda: str(uuid4()))
    
    # Document Metadata
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)
    task_id: Optional[str] = None
    agent_persona_id: Optional[str] = None
    
    # Document State
    status: Literal["active", "completed", "error", "paused"] = "active"
    current_agent: Optional[str] = None
    
    # Additional Metadata
    metadata: Dict[str, Any] = Field(default_factory=dict)
    
    def add_turn(self, turn: MCPTurn) -> None:
        """Add a new turn to the document."""
        self.turns.append(turn)
        self.updated_at = datetime.utcnow()
    
    def get_turns_by_role(self, role: str) -> List[MCPTurn]:
        """Get all turns with specified role."""
        return [turn for turn in self.turns if turn.role == role]
    
    def get_latest_turn(self) -> Optional[MCPTurn]:
        """Get the most recent turn."""
        return self.turns[-1] if self.turns else None
    
    def get_tool_sequence(self) -> List[MCPTurn]:
        """Get all tool-related turns in sequence."""
        return [turn for turn in self.turns if turn.role in ['tool_code', 'tool_output']]
    
    @validator('turns')
    def validate_turn_sequence(cls, v):
        """Validate that turns follow valid MCP patterns."""
        if not v:
            return v
        
        # Check for alternating tool_code/tool_output pairs
        tool_turns = [turn for turn in v if turn.role in ['tool_code', 'tool_output']]
        for i in range(0, len(tool_turns) - 1, 2):
            if i + 1 < len(tool_turns):
                if (tool_turns[i].role != 'tool_code' or 
                    tool_turns[i + 1].role != 'tool_output' or
                    tool_turns[i].tool_name != tool_turns[i + 1].tool_name):
                    raise ValueError("tool_code turns must be followed by matching tool_output turns")
        
        return v
    
    class Config:
        json_encoders = {
            datetime: lambda v: v.isoformat(),
            UUID: lambda v: str(v)
        }