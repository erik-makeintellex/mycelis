"""
CAL - Cognitive Abstraction Layer for MYCELIS Platform.

The Cognitive Abstraction Layer provides a unified interface for interacting
with various AI models and providers. It abstracts away the differences between
local and cloud AI services, providing a consistent API for the AI Teams.
"""

from .client import CALClient
from .models import AIModel, ModelProvider, ModelCapability
from .providers import OllamaProvider, OpenAIProvider, LocalAIProvider

__all__ = [
    "CALClient",
    "AIModel", 
    "ModelProvider",
    "ModelCapability",
    "OllamaProvider",
    "OpenAIProvider", 
    "LocalAIProvider"
]