"""
Live AI Backend Integration Tests - Entry Point Module.

This module provides backward compatibility by importing all live agent integration
tests from their focused, smaller modules. This maintains existing test discovery
while organizing tests into manageable, focused files.

For direct access to specific test categories, import from:
- test_ollama_connectivity: Basic Ollama service connectivity tests
- test_ai_provider_integration: AI Provider Manager integration tests
- test_agent_runtime_integration: Agent Runtime integration tests
- test_executive_briefing_integration: Executive Briefing workflow tests
"""

# Import all test classes for backward compatibility
from .test_ollama_connectivity import TestOllamaConnectivity
from .test_ai_provider_integration import TestAIProviderIntegration
from .test_agent_runtime_basic import TestAgentRuntimeBasic
from .test_phase_m1_integration import TestPhaseM1Integration
from .test_executive_briefing_integration import TestExecutiveBriefingIntegration

# Alias for backward compatibility
TestLiveAgentIntegration = TestAgentRuntimeBasic
TestPhaseM1ExecutiveBriefingReadiness = TestExecutiveBriefingIntegration
TestAgentRuntimeIntegration = TestAgentRuntimeBasic

__all__ = [
    'TestOllamaConnectivity',
    'TestAIProviderIntegration',
    'TestAgentRuntimeBasic',
    'TestPhaseM1Integration',
    'TestExecutiveBriefingIntegration',
    'TestLiveAgentIntegration',  # Backward compatibility alias
    'TestAgentRuntimeIntegration',  # Backward compatibility alias
    'TestPhaseM1ExecutiveBriefingReadiness'  # Backward compatibility alias
]