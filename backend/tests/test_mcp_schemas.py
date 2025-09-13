"""
Unit tests for MCP schemas and validators.

Tests the Model Context Protocol document and validation functionality.
"""

import pytest
from datetime import datetime
from typing import Dict, Any

from app.schemas.mcp.document import MCPTurn, MCPDocument
from app.schemas.mcp.validators import (
    validate_xml_prompt,
    validate_mcp_document,
    extract_xml_tags
)


class TestMCPTurn:
    """Test MCPTurn schema and validation."""
    
    def test_user_turn_creation(self):
        """Test creating a user turn."""
        turn = MCPTurn(
            role="user",
            content="Please analyze this data"
        )
        
        assert turn.role == "user"
        assert turn.content == "Please analyze this data"
        assert turn.tool_name is None
        assert turn.tool_params is None
        assert isinstance(turn.timestamp, datetime)
        assert turn.turn_id is not None
    
    def test_assistant_turn_with_monologue(self):
        """Test creating an assistant turn with internal monologue."""
        monologue = "<internal_monologue>Let me think about this...</internal_monologue>"
        
        turn = MCPTurn(
            role="assistant",
            content="I'll help you analyze the data",
            agent_id="agent_123",
            internal_monologue=monologue
        )
        
        assert turn.role == "assistant"
        assert turn.agent_id == "agent_123"
        assert turn.internal_monologue == monologue
    
    def test_tool_code_turn_validation(self):
        """Test tool_code turn validation."""
        turn = MCPTurn(
            role="tool_code",
            content="Execute file operation",
            tool_name="write_text_file",
            tool_params={"path": "/tmp/test.txt", "content": "hello"}
        )
        
        assert turn.role == "tool_code"
        assert turn.tool_name == "write_text_file"
        assert turn.tool_params == {"path": "/tmp/test.txt", "content": "hello"}
    
    def test_tool_code_missing_tool_name(self):
        """Test tool_code turn requires tool_name."""
        with pytest.raises(ValueError, match="tool_name required"):
            MCPTurn(
                role="tool_code",
                content="Execute tool",
                tool_params={"param": "value"}
            )
    
    def test_tool_output_turn(self):
        """Test tool_output turn."""
        turn = MCPTurn(
            role="tool_output",
            content="File written successfully",
            tool_name="write_text_file",
            metadata={"success": True}
        )
        
        assert turn.role == "tool_output"
        assert turn.tool_name == "write_text_file"
        assert turn.tool_params is None
        assert turn.metadata["success"] is True
    
    def test_tool_params_validation(self):
        """Test tool_params validation for different roles."""
        # tool_params should be None for non-tool_code turns
        with pytest.raises(ValueError, match="tool_params only allowed"):
            MCPTurn(
                role="user",
                content="Hello",
                tool_params={"invalid": "param"}
            )


class TestMCPDocument:
    """Test MCPDocument schema and operations."""
    
    def test_empty_document_creation(self):
        """Test creating empty MCP document."""
        doc = MCPDocument()
        
        assert len(doc.turns) == 0
        assert doc.status == "active"
        assert doc.document_id is not None
        assert isinstance(doc.created_at, datetime)
    
    def test_document_with_initial_turns(self):
        """Test creating document with initial turns."""
        turns = [
            MCPTurn(role="user", content="Hello"),
            MCPTurn(role="assistant", content="Hi there!")
        ]
        
        doc = MCPDocument(
            turns=turns,
            task_id="task_123"
        )
        
        assert len(doc.turns) == 2
        assert doc.task_id == "task_123"
        assert doc.turns[0].role == "user"
        assert doc.turns[1].role == "assistant"
    
    def test_add_turn(self):
        """Test adding turns to document."""
        doc = MCPDocument()
        original_updated = doc.updated_at
        
        turn = MCPTurn(role="user", content="New message")
        doc.add_turn(turn)
        
        assert len(doc.turns) == 1
        assert doc.turns[0] is turn
        assert doc.updated_at > original_updated
    
    def test_get_turns_by_role(self):
        """Test filtering turns by role."""
        doc = MCPDocument(turns=[
            MCPTurn(role="user", content="User 1"),
            MCPTurn(role="assistant", content="Assistant 1"),
            MCPTurn(role="user", content="User 2"),
            MCPTurn(role="tool_code", content="Tool", tool_name="test_tool")
        ])
        
        user_turns = doc.get_turns_by_role("user")
        assert len(user_turns) == 2
        assert all(turn.role == "user" for turn in user_turns)
        
        tool_turns = doc.get_turns_by_role("tool_code")
        assert len(tool_turns) == 1
        assert tool_turns[0].tool_name == "test_tool"
    
    def test_get_latest_turn(self):
        """Test getting latest turn."""
        doc = MCPDocument()
        assert doc.get_latest_turn() is None
        
        turn1 = MCPTurn(role="user", content="First")
        turn2 = MCPTurn(role="assistant", content="Second")
        
        doc.add_turn(turn1)
        assert doc.get_latest_turn() is turn1
        
        doc.add_turn(turn2)
        assert doc.get_latest_turn() is turn2
    
    def test_get_tool_sequence(self):
        """Test getting tool-related turns."""
        doc = MCPDocument(turns=[
            MCPTurn(role="user", content="Please write file"),
            MCPTurn(role="tool_code", content="Writing file", tool_name="write_file"),
            MCPTurn(role="tool_output", content="File written", tool_name="write_file"),
            MCPTurn(role="assistant", content="Done")
        ])
        
        tool_sequence = doc.get_tool_sequence()
        assert len(tool_sequence) == 2
        assert tool_sequence[0].role == "tool_code"
        assert tool_sequence[1].role == "tool_output"
    
    def test_turn_sequence_validation(self):
        """Test validation of turn sequences."""
        # Valid sequence: tool_code followed by tool_output
        valid_turns = [
            MCPTurn(role="user", content="Start"),
            MCPTurn(role="tool_code", content="Tool", tool_name="test_tool"),
            MCPTurn(role="tool_output", content="Result", tool_name="test_tool")
        ]
        
        doc = MCPDocument(turns=valid_turns)
        assert len(doc.turns) == 3
        
        # Invalid sequence: tool_code without matching tool_output
        with pytest.raises(ValueError, match="tool_code turns must be followed"):
            MCPDocument(turns=[
                MCPTurn(role="tool_code", content="Tool", tool_name="tool1"),
                MCPTurn(role="tool_output", content="Result", tool_name="tool2")  # Wrong tool name
            ])


class TestXMLPromptValidation:
    """Test XML prompt validation functionality."""
    
    def test_valid_xml_prompt(self):
        """Test validation of properly structured XML prompt."""
        prompt = """
        <instructions>
        You are a helpful AI assistant with expertise in data analysis.
        </instructions>
        <tools>
        write_text_file, read_text_file
        </tools>
        <examples>
        Example usage here
        </examples>
        """
        
        assert validate_xml_prompt(prompt) is True
    
    def test_minimal_valid_prompt(self):
        """Test minimal valid XML prompt."""
        prompt = """
        <instructions>Basic instructions</instructions>
        <tools></tools>
        """
        
        assert validate_xml_prompt(prompt) is True
    
    def test_empty_prompt(self):
        """Test empty prompt validation."""
        with pytest.raises(ValueError, match="System prompt cannot be empty"):
            validate_xml_prompt("")
        
        with pytest.raises(ValueError, match="System prompt cannot be empty"):
            validate_xml_prompt("   ")
    
    def test_missing_instructions_tag(self):
        """Test missing instructions tag."""
        prompt = "<tools>some tools</tools>"
        
        with pytest.raises(ValueError, match="Missing required XML tags: instructions"):
            validate_xml_prompt(prompt)
    
    def test_missing_tools_tag(self):
        """Test missing tools tag."""
        prompt = "<instructions>Some instructions</instructions>"
        
        with pytest.raises(ValueError, match="Missing required XML tags: tools"):
            validate_xml_prompt(prompt)
    
    def test_empty_instructions_tag(self):
        """Test empty instructions tag."""
        prompt = """
        <instructions></instructions>
        <tools>write_file</tools>
        """
        
        with pytest.raises(ValueError, match="instructions.*cannot be empty"):
            validate_xml_prompt(prompt)
    
    def test_malformed_xml(self):
        """Test malformed XML validation."""
        prompt = """
        <instructions>Valid instructions
        <tools>Missing closing tag
        """
        
        with pytest.raises(ValueError, match="Invalid XML structure"):
            validate_xml_prompt(prompt)
    
    def test_extract_xml_tags(self):
        """Test XML tag content extraction."""
        prompt = """
        <instructions>Be helpful and accurate</instructions>
        <tools>write_file, read_file</tools>
        <examples>Example: write_file(path="/tmp/test.txt", content="hello")</examples>
        """
        
        tags = extract_xml_tags(prompt)
        
        assert tags["instructions"] == "Be helpful and accurate"
        assert tags["tools"] == "write_file, read_file"
        assert "write_file(path=" in tags["examples"]
    
    def test_extract_xml_tags_malformed(self):
        """Test XML tag extraction with malformed XML."""
        prompt = "<instructions>Valid</instructions><broken"
        
        tags = extract_xml_tags(prompt)
        assert tags == {}  # Should return empty dict for malformed XML


class TestMCPDocumentValidation:
    """Test MCP document validation functionality."""
    
    def test_valid_mcp_document(self):
        """Test validation of valid MCP document."""
        document_data = {
            "turns": [
                {
                    "role": "user",
                    "content": "Hello",
                    "timestamp": datetime.utcnow().isoformat(),
                    "turn_id": "turn_1"
                }
            ],
            "document_id": "doc_123",
            "status": "active"
        }
        
        doc = validate_mcp_document(document_data)
        assert isinstance(doc, MCPDocument)
        assert len(doc.turns) == 1
        assert doc.turns[0].role == "user"
    
    def test_invalid_mcp_document_structure(self):
        """Test validation with invalid document structure."""
        invalid_data = {
            "turns": [
                {
                    "role": "invalid_role",  # Invalid role
                    "content": "Hello"
                }
            ]
        }
        
        with pytest.raises(ValueError, match="Invalid MCP document structure"):
            validate_mcp_document(invalid_data)
    
    def test_mcp_compliance_validation(self):
        """Test MCP protocol compliance validation."""
        # Test 1: Document with unmatched tool_code (after valid start)
        invalid_data_unmatched = {
            "turns": [
                {
                    "role": "user",
                    "content": "Start task",
                    "timestamp": datetime.utcnow().isoformat(),
                    "turn_id": "turn_0"
                },
                {
                    "role": "tool_code",
                    "content": "Execute tool",
                    "tool_name": "test_tool",
                    "timestamp": datetime.utcnow().isoformat(),
                    "turn_id": "turn_1"
                }
                # Missing tool_output turn
            ]
        }
        
        with pytest.raises(ValueError, match="Unmatched tool_code turns"):
            validate_mcp_document(invalid_data_unmatched)
        
        # Test 2: Document starting with tool_code (invalid start)
        invalid_start_data = {
            "turns": [
                {
                    "role": "tool_code",
                    "content": "Execute tool",
                    "tool_name": "test_tool",
                    "timestamp": datetime.utcnow().isoformat(),
                    "turn_id": "turn_1"
                }
            ]
        }
        
        with pytest.raises(ValueError, match="MCP document should start with user or assistant turn"):
            validate_mcp_document(invalid_start_data)