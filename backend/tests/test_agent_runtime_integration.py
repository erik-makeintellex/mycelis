"""
Agent Runtime integration tests - Entry Point Module.

This module provides backward compatibility by importing all Agent Runtime integration
tests from their focused, smaller modules. This maintains existing test discovery
while organizing tests into manageable, focused files.

For direct access to specific test categories, import from:
- test_agent_runtime_basic: Basic Agent Runtime functionality tests
- test_phase_m1_integration: Phase M.1 specific deliverable tests
"""

# Import all test classes for backward compatibility
from .test_agent_runtime_basic import TestAgentRuntimeBasic
from .test_phase_m1_integration import TestPhaseM1Integration

# Alias for backward compatibility
TestAgentRuntimeIntegration = TestAgentRuntimeBasic

__all__ = [
    'TestAgentRuntimeBasic',
    'TestPhaseM1Integration',
    'TestAgentRuntimeIntegration'  # Backward compatibility alias
]