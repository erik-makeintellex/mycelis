"""
Task and Context Models for MCP Integration.

SQLAlchemy models for the Model Context Protocol implementation.
These models store the core Context object and task execution state.
"""

import uuid
from datetime import datetime
from typing import Any, Dict, Optional

from sqlalchemy import Column, DateTime, ForeignKey, Integer, String, Text, JSON
from sqlalchemy.dialects.postgresql import JSONB, UUID
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func

from app.core.database import Base


class Task(Base):
    """
    Main task entity representing an executive brief or similar workflow.
    
    The task contains metadata and links to the Context object that holds
    the actual execution state and data.
    """
    __tablename__ = "tasks"

    # Primary Key
    task_id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4, index=True)
    
    # Task Metadata
    title = Column(String(255), nullable=False, index=True)
    description = Column(Text, nullable=True)
    task_type = Column(String(100), nullable=False, index=True)  # e.g., 'executive_brief'
    
    # Status Tracking
    status = Column(String(50), nullable=False, default="pending", index=True)
    priority = Column(String(20), nullable=False, default="medium")
    
    # Team Assignment
    team_id = Column(UUID(as_uuid=True), nullable=True, index=True)
    assigned_team_name = Column(String(255), nullable=True)
    
    # Progress Tracking
    progress_percentage = Column(Integer, default=0)
    current_step = Column(String(255), nullable=True)
    
    # Task Parameters and Metadata
    parameters = Column(JSONB, default=dict)  # Task-specific parameters
    task_metadata = Column(JSONB, default=dict)    # Additional metadata
    
    # Error Handling
    error_message = Column(Text, nullable=True)
    
    # Final Result Reference
    result = Column(JSONB, nullable=True)     # Final task result
    
    # Timestamps
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False)
    started_at = Column(DateTime(timezone=True), nullable=True)
    completed_at = Column(DateTime(timezone=True), nullable=True)
    
    # Relationships
    context = relationship("TaskContext", back_populates="task", uselist=False, cascade="all, delete-orphan")
    outputs = relationship("TaskOutput", back_populates="task", cascade="all, delete-orphan")

    def __repr__(self):
        return f"<Task(task_id={self.task_id}, title='{self.title}', status='{self.status}')>"


class TaskContext(Base):
    """
    MCP Context storage - the core of the Model Context Protocol implementation.
    
    This table stores the entire execution context as a JSONB object.
    The context contains:
    - Initial prompt and parameters
    - Agent-to-agent messages and tool outputs
    - Intermediate research findings
    - Final generated report
    - Error states and recovery information
    """
    __tablename__ = "task_contexts"

    # Primary Key (Foreign Key to Task)
    task_id = Column(UUID(as_uuid=True), ForeignKey("tasks.task_id"), primary_key=True)
    
    # The Core MCP Context Object
    context_data = Column(JSONB, nullable=False, default=dict)
    """
    The context_data JSONB field contains the entire state for a running task.
    
    Example structure:
    {
        "task_metadata": {
            "task_id": "uuid",
            "task_type": "executive_brief",
            "created_at": "timestamp",
            "user_request": "original user prompt"
        },
        "team_composition": [
            {"agent_type": "researcher", "role": "primary_research"},
            {"agent_type": "writer", "role": "content_generation"}
        ],
        "execution_state": {
            "current_agent": "researcher",
            "current_step": "web_search",
            "completion_status": "in_progress"
        },
        "agent_messages": [
            {
                "from": "orchestrator",
                "to": "researcher", 
                "timestamp": "...",
                "content": "Begin research on company X"
            },
            {
                "from": "researcher",
                "to": "writer",
                "timestamp": "...",
                "content": "Research findings: ...",
                "tool_outputs": ["web_search_results", "document_analysis"]
            }
        ],
        "tool_outputs": {
            "web_search_results": [...],
            "document_analysis": [...],
            "data_extraction": [...]
        },
        "intermediate_results": {
            "research_summary": "...",
            "key_findings": [...]
        },
        "outputs": {
            "final_report": "...",
            "csv_data": "...",
            "attachments": [...]
        },
        "error_log": [
            {
                "timestamp": "...",
                "agent": "researcher",
                "error": "API timeout",
                "recovery_action": "retry with different endpoint"
            }
        ]
    }
    """
    
    # Context Version and Tracking
    version = Column(Integer, nullable=False, default=1)
    last_updated_by = Column(String(100), nullable=True)  # Which agent/process last updated
    
    # Timestamps
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False)
    
    # Relationships
    task = relationship("Task", back_populates="context")

    def __repr__(self):
        return f"<TaskContext(task_id={self.task_id}, version={self.version})>"


class TaskOutput(Base):
    """
    Final task outputs extracted from the Context after completion.
    
    This table is populated by a finalization process that extracts
    structured data from the context_data JSONB field after a task completes.
    """
    __tablename__ = "task_outputs"

    # Primary Key
    output_id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    
    # Foreign Key to Task
    task_id = Column(UUID(as_uuid=True), ForeignKey("tasks.task_id"), nullable=False, index=True)
    
    # Output Classification
    output_type = Column(String(100), nullable=False)  # e.g., 'executive_summary', 'csv_export', 'research_report'
    output_format = Column(String(50), nullable=False)  # e.g., 'text', 'json', 'csv', 'pdf'
    
    # Output Content
    content = Column(JSONB, nullable=False)  # The actual output content
    file_path = Column(String(500), nullable=True)  # Path to file if stored separately
    
    # Output Metadata
    title = Column(String(255), nullable=False)
    description = Column(Text, nullable=True)
    output_metadata = Column(JSONB, default=dict)  # Additional output metadata
    
    # Quality Metrics
    confidence_score = Column(Integer, nullable=True)  # 0-100 confidence rating
    quality_score = Column(Integer, nullable=True)    # 0-100 quality rating
    
    # Timestamps
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    
    # Relationships
    task = relationship("Task", back_populates="outputs")

    def __repr__(self):
        return f"<TaskOutput(output_id={self.output_id}, type='{self.output_type}', task_id={self.task_id})>"


class Team(Base):
    """
    AI Team entity for managing agent compositions.
    
    Teams define the sequence of agents that will process a Context object.
    """
    __tablename__ = "teams"

    # Primary Key
    team_id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4, index=True)
    
    # Team Metadata
    name = Column(String(255), nullable=False, index=True)
    team_type = Column(String(100), nullable=False, index=True)  # e.g., 'executive_briefing'
    description = Column(Text, nullable=True)
    
    # Team Status
    status = Column(String(50), nullable=False, default="deploying", index=True)
    
    # Team Configuration
    configuration = Column(JSONB, nullable=False, default=dict)
    """
    Team configuration structure:
    {
        "ai_provider": "ollama",
        "model": "llama3.1:latest",
        "agents": [
            {
                "type": "researcher",
                "role": "primary_research",
                "tools": ["web_search", "document_analysis"],
                "config": {...}
            },
            {
                "type": "writer", 
                "role": "content_generation",
                "tools": ["text_generation", "formatting"],
                "config": {...}
            }
        ],
        "workflow": {
            "sequence": ["researcher", "writer"],
            "error_handling": "retry_once",
            "timeout_minutes": 30
        }
    }
    """
    
    # Agent Metrics
    agents_count = Column(Integer, default=0)
    current_task = Column(String(255), nullable=True)
    error_message = Column(Text, nullable=True)
    
    # Timestamps
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False)

    def __repr__(self):
        return f"<Team(team_id={self.team_id}, name='{self.name}', status='{self.status}')>"