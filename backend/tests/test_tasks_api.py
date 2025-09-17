"""
Tasks API Tests - Entry Point Module.

This module provides backward compatibility by importing all Tasks API
tests from their focused, smaller modules. This maintains existing
test discovery while organizing tests into manageable, focused files.

For direct access to specific test categories, import from:
- test_tasks_creation: Task creation and validation tests
- test_tasks_status: Task status and result retrieval tests
- test_tasks_management: Task management, cancellation, and listing tests
- test_tasks_integration: Integration and concurrent operation tests
"""

# Import all test classes for backward compatibility
from .test_tasks_creation import TestTasksCreation
from .test_tasks_status import TestTasksStatus
from .test_tasks_management import TestTasksManagement
from .test_tasks_integration import TestTasksIntegration

# Alias for backward compatibility
TestTasksAPIEndpoints = TestTasksCreation

__all__ = [
    'TestTasksCreation',
    'TestTasksStatus',
    'TestTasksManagement',
    'TestTasksIntegration',
    'TestTasksAPIEndpoints'  # Backward compatibility alias
]