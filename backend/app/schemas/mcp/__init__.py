"""
MCP (Model Context Protocol) schemas and validators.
"""

from .document import MCPDocument, MCPTurn
from .validators import validate_xml_prompt, validate_mcp_document

__all__ = ["MCPDocument", "MCPTurn", "validate_xml_prompt", "validate_mcp_document"]