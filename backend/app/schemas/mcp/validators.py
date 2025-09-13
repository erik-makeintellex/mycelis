"""
Validators for MCP compliance and XML-structured prompts.
"""

import re
import xml.etree.ElementTree as ET
from typing import Any, Dict, List

from pydantic import ValidationError

from .document import MCPDocument


def validate_xml_prompt(prompt: str) -> bool:
    """
    Validate that a system prompt contains required XML structure.
    
    Per CLAUDE.md requirements, system prompts must be structured with:
    - <instructions> tag
    - <tools> tag (can be empty)
    - Optional: <examples>, <context>, <constraints>
    
    Args:
        prompt: The system prompt to validate
        
    Returns:
        bool: True if valid XML structure with required tags
        
    Raises:
        ValueError: If XML is malformed or missing required tags
    """
    if not prompt or not prompt.strip():
        raise ValueError("System prompt cannot be empty")
    
    # Check for required XML tags
    required_tags = ['instructions', 'tools']
    optional_tags = ['examples', 'context', 'constraints', 'internal_monologue']
    
    # Basic XML validation - ensure it can be parsed
    try:
        # Wrap in root element for parsing
        wrapped_prompt = f"<prompt>{prompt}</prompt>"
        root = ET.fromstring(wrapped_prompt)
    except ET.ParseError as e:
        raise ValueError(f"Invalid XML structure: {str(e)}")
    
    # Check for required tags
    found_tags = {child.tag for child in root}
    missing_required = set(required_tags) - found_tags
    
    if missing_required:
        raise ValueError(f"Missing required XML tags: {', '.join(missing_required)}")
    
    # Validate instructions tag is not empty
    instructions = root.find('instructions')
    if instructions is None or not instructions.text or not instructions.text.strip():
        raise ValueError("The <instructions> tag cannot be empty")
    
    # Validate tools tag exists (can be empty)
    tools = root.find('tools')
    if tools is None:
        raise ValueError("The <tools> tag is required (can be empty)")
    
    return True


def validate_mcp_document(document_data: Dict[str, Any]) -> MCPDocument:
    """
    Validate and parse MCP document data into MCPDocument model.
    
    Args:
        document_data: Dictionary containing MCP document data
        
    Returns:
        MCPDocument: Validated MCP document
        
    Raises:
        ValidationError: If document structure is invalid
        ValueError: If document fails MCP compliance checks
    """
    try:
        # Parse with Pydantic validation
        document = MCPDocument(**document_data)
    except ValidationError as e:
        raise ValueError(f"Invalid MCP document structure: {str(e)}")
    
    # Additional MCP compliance checks
    _validate_mcp_compliance(document)
    
    return document


def _validate_mcp_compliance(document: MCPDocument) -> None:
    """
    Internal validation for MCP protocol compliance.
    
    Args:
        document: MCPDocument to validate
        
    Raises:
        ValueError: If document violates MCP protocol rules
    """
    turns = document.turns
    
    if not turns:
        return  # Empty document is valid
    
    # Rule 1: First turn should typically be 'user' (task initiation)
    if turns[0].role not in ['user', 'assistant']:
        raise ValueError("MCP document should start with user or assistant turn")
    
    # Rule 2: Tool turns must come in code/output pairs
    tool_code_awaiting_output = []
    
    for i, turn in enumerate(turns):
        if turn.role == 'tool_code':
            tool_code_awaiting_output.append((i, turn.tool_name))
        elif turn.role == 'tool_output':
            if not tool_code_awaiting_output:
                raise ValueError(f"tool_output turn at index {i} has no matching tool_code")
            
            code_index, code_tool_name = tool_code_awaiting_output.pop(0)
            if turn.tool_name != code_tool_name:
                raise ValueError(
                    f"tool_output turn at index {i} tool_name '{turn.tool_name}' "
                    f"does not match tool_code at index {code_index} '{code_tool_name}'"
                )
    
    # Rule 3: All tool_code turns must have matching tool_output
    if tool_code_awaiting_output:
        unmatched = [f"index {idx}: {tool}" for idx, tool in tool_code_awaiting_output]
        raise ValueError(f"Unmatched tool_code turns: {', '.join(unmatched)}")
    
    # Rule 4: Assistant turns with internal_monologue should precede actions
    for i, turn in enumerate(turns):
        if turn.role == 'assistant' and turn.internal_monologue:
            # This is valid - agents should think before acting
            pass
    
    # Rule 5: Validate turn timestamps are in order
    for i in range(1, len(turns)):
        if turns[i].timestamp < turns[i-1].timestamp:
            raise ValueError(f"Turn timestamps out of order at index {i}")


def extract_xml_tags(prompt: str) -> Dict[str, str]:
    """
    Extract XML tag content from a structured prompt.
    
    Args:
        prompt: XML-structured prompt
        
    Returns:
        Dict mapping tag names to their text content
    """
    try:
        wrapped_prompt = f"<prompt>{prompt}</prompt>"
        root = ET.fromstring(wrapped_prompt)
        
        result = {}
        for child in root:
            result[child.tag] = child.text or ""
        
        return result
    except ET.ParseError:
        return {}