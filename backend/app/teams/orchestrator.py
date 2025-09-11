"""
TeamPlayer Orchestrator for MYCELIS Platform.

The orchestrator manages AI Team lifecycle, coordination between agents,
and workflow execution. It provides the main interface for deploying
and managing AI Teams in the MYCELIS platform.
"""

import asyncio
import time
import uuid
from typing import Dict, List, Optional, Any
from enum import Enum

from app.core.config import settings
from app.core.logging import get_logger
from app.cal.client import cal_client

from .definitions import TeamDefinition, AgentDefinition, WorkflowStep
from .execution import TaskExecutionEngine

logger = get_logger(__name__)


class TeamStatus(str, Enum):
    """AI Team status states."""
    INITIALIZING = "initializing"
    READY = "ready"
    EXECUTING = "executing" 
    COMPLETED = "completed"
    FAILED = "failed"
    PAUSED = "paused"
    CANCELLED = "cancelled"


class TeamInstance:
    """Running instance of an AI Team."""
    
    def __init__(self, team_definition: TeamDefinition, task_context: Dict[str, Any]):
        self.id = str(uuid.uuid4())
        self.team_definition = team_definition
        self.task_context = task_context
        self.status = TeamStatus.INITIALIZING
        self.created_at = time.time()
        self.started_at: Optional[float] = None
        self.completed_at: Optional[float] = None
        
        # Runtime state
        self.current_step: Optional[str] = None
        self.completed_steps: List[str] = []
        self.step_outputs: Dict[str, Any] = {}
        self.error_message: Optional[str] = None
        
        # Execution engine
        self.execution_engine: Optional[TaskExecutionEngine] = None
        
    @property
    def duration_seconds(self) -> Optional[float]:
        """Get execution duration in seconds."""
        if not self.started_at:
            return None
        end_time = self.completed_at or time.time()
        return end_time - self.started_at
        
    def get_progress(self) -> Dict[str, Any]:
        """Get team execution progress."""
        total_steps = len(self.team_definition.workflow)
        completed_count = len(self.completed_steps)
        
        return {
            "team_id": self.id,
            "status": self.status.value,
            "current_step": self.current_step,
            "completed_steps": completed_count,
            "total_steps": total_steps,
            "progress_percentage": (completed_count / total_steps * 100) if total_steps > 0 else 0,
            "duration_seconds": self.duration_seconds,
            "error_message": self.error_message
        }


class TeamOrchestrator:
    """
    Main orchestrator for AI Teams.
    
    Manages team deployment, execution coordination, and lifecycle.
    Provides the primary interface for interacting with AI Teams.
    """
    
    def __init__(self):
        self.active_teams: Dict[str, TeamInstance] = {}
        self.is_initialized = False
        
    async def initialize(self) -> bool:
        """Initialize the orchestrator and dependencies."""
        logger.info("team_orchestrator_initializing")
        
        try:
            # Initialize CAL client for AI model access
            if not cal_client.is_initialized:
                cal_initialized = await cal_client.initialize()
                if not cal_initialized:
                    logger.error("team_orchestrator_cal_initialization_failed")
                    return False
                    
            self.is_initialized = True
            logger.info("team_orchestrator_initialized")
            return True
            
        except Exception as e:
            logger.error("team_orchestrator_initialization_failed", error=str(e))
            return False
            
    async def deploy_team(
        self,
        team_definition: TeamDefinition,
        task_context: Dict[str, Any]
    ) -> TeamInstance:
        """
        Deploy an AI Team for task execution.
        
        Args:
            team_definition: The team configuration to deploy
            task_context: Context and parameters for the task
            
        Returns:
            TeamInstance: The deployed team instance
            
        Raises:
            RuntimeError: If orchestrator not initialized or deployment fails
        """
        if not self.is_initialized:
            raise RuntimeError("Orchestrator not initialized")
            
        logger.info(
            "team_deployment_requested",
            team_id=team_definition.id,
            team_name=team_definition.name
        )
        
        try:
            # Validate team definition
            validation_errors = team_definition.validate_definition()
            if validation_errors:
                raise ValueError(f"Team definition validation failed: {validation_errors}")
                
            # Create team instance
            team_instance = TeamInstance(team_definition, task_context)
            
            # Initialize execution engine
            team_instance.execution_engine = TaskExecutionEngine(
                team_instance.team_definition,
                cal_client
            )
            
            # Register team instance
            self.active_teams[team_instance.id] = team_instance
            team_instance.status = TeamStatus.READY
            
            logger.info(
                "team_deployed_successfully",
                team_instance_id=team_instance.id,
                team_definition_id=team_definition.id
            )
            
            return team_instance
            
        except Exception as e:
            logger.error(
                "team_deployment_failed",
                team_id=team_definition.id,
                error=str(e),
                error_type=type(e).__name__
            )
            raise RuntimeError(f"Team deployment failed: {str(e)}")
            
    async def execute_team_task(
        self,
        team_instance_id: str,
        task_input: Dict[str, Any]
    ) -> Dict[str, Any]:
        """
        Execute a task using the deployed team.
        
        Args:
            team_instance_id: ID of the team instance
            task_input: Input parameters for the task
            
        Returns:
            Dict containing task execution results
            
        Raises:
            ValueError: If team instance not found
            RuntimeError: If execution fails
        """
        team_instance = self.active_teams.get(team_instance_id)
        if not team_instance:
            raise ValueError(f"Team instance {team_instance_id} not found")
            
        if team_instance.status not in [TeamStatus.READY, TeamStatus.PAUSED]:
            raise RuntimeError(f"Team {team_instance_id} not ready for execution (status: {team_instance.status})")
            
        logger.info(
            "team_task_execution_started",
            team_instance_id=team_instance_id,
            team_name=team_instance.team_definition.name
        )
        
        try:
            # Update team status
            team_instance.status = TeamStatus.EXECUTING
            team_instance.started_at = time.time()
            
            # Execute workflow using execution engine
            result = await team_instance.execution_engine.execute_workflow(
                task_input,
                team_instance.task_context
            )
            
            # Update completion status
            team_instance.status = TeamStatus.COMPLETED
            team_instance.completed_at = time.time()
            
            logger.info(
                "team_task_execution_completed",
                team_instance_id=team_instance_id,
                duration_seconds=team_instance.duration_seconds
            )
            
            return result
            
        except Exception as e:
            team_instance.status = TeamStatus.FAILED
            team_instance.error_message = str(e)
            team_instance.completed_at = time.time()
            
            logger.error(
                "team_task_execution_failed",
                team_instance_id=team_instance_id,
                error=str(e),
                error_type=type(e).__name__
            )
            raise RuntimeError(f"Team task execution failed: {str(e)}")
            
    async def get_team_status(self, team_instance_id: str) -> Dict[str, Any]:
        """Get the current status of a team instance."""
        team_instance = self.active_teams.get(team_instance_id)
        if not team_instance:
            raise ValueError(f"Team instance {team_instance_id} not found")
            
        return team_instance.get_progress()
        
    async def cancel_team_execution(self, team_instance_id: str) -> bool:
        """
        Cancel team execution.
        
        Args:
            team_instance_id: ID of the team instance to cancel
            
        Returns:
            bool: True if cancellation successful
        """
        team_instance = self.active_teams.get(team_instance_id)
        if not team_instance:
            raise ValueError(f"Team instance {team_instance_id} not found")
            
        if team_instance.status != TeamStatus.EXECUTING:
            logger.warning(
                "team_cancellation_ignored",
                team_instance_id=team_instance_id,
                current_status=team_instance.status.value
            )
            return False
            
        try:
            # Cancel execution if engine supports it
            if team_instance.execution_engine and hasattr(team_instance.execution_engine, 'cancel'):
                await team_instance.execution_engine.cancel()
                
            team_instance.status = TeamStatus.CANCELLED
            team_instance.completed_at = time.time()
            
            logger.info("team_execution_cancelled", team_instance_id=team_instance_id)
            return True
            
        except Exception as e:
            logger.error(
                "team_cancellation_failed",
                team_instance_id=team_instance_id,
                error=str(e)
            )
            return False
            
    async def cleanup_team(self, team_instance_id: str) -> bool:
        """
        Clean up a team instance and free resources.
        
        Args:
            team_instance_id: ID of the team instance to cleanup
            
        Returns:
            bool: True if cleanup successful
        """
        team_instance = self.active_teams.get(team_instance_id)
        if not team_instance:
            return False
            
        try:
            # Cancel if still executing
            if team_instance.status == TeamStatus.EXECUTING:
                await self.cancel_team_execution(team_instance_id)
                
            # Cleanup execution engine
            if team_instance.execution_engine and hasattr(team_instance.execution_engine, 'cleanup'):
                await team_instance.execution_engine.cleanup()
                
            # Remove from active teams
            del self.active_teams[team_instance_id]
            
            logger.info("team_instance_cleaned_up", team_instance_id=team_instance_id)
            return True
            
        except Exception as e:
            logger.error(
                "team_cleanup_failed",
                team_instance_id=team_instance_id,
                error=str(e)
            )
            return False
            
    async def list_active_teams(self) -> List[Dict[str, Any]]:
        """List all active team instances with their status."""
        return [
            {
                "team_instance_id": team_id,
                "team_name": instance.team_definition.name,
                "team_definition_id": instance.team_definition.id,
                "status": instance.status.value,
                "created_at": instance.created_at,
                "duration_seconds": instance.duration_seconds
            }
            for team_id, instance in self.active_teams.items()
        ]
        
    async def get_team_health(self) -> Dict[str, Any]:
        """Get overall health status of the orchestrator and active teams."""
        active_count = len(self.active_teams)
        executing_count = sum(1 for t in self.active_teams.values() if t.status == TeamStatus.EXECUTING)
        failed_count = sum(1 for t in self.active_teams.values() if t.status == TeamStatus.FAILED)
        
        return {
            "orchestrator_initialized": self.is_initialized,
            "active_teams": active_count,
            "executing_teams": executing_count,
            "failed_teams": failed_count,
            "cal_client_available": cal_client.is_initialized if cal_client else False,
            "timestamp": time.time()
        }
        
    async def shutdown(self):
        """Shutdown the orchestrator and cleanup all resources."""
        logger.info("team_orchestrator_shutting_down", active_teams=len(self.active_teams))
        
        # Cancel all executing teams
        for team_id in list(self.active_teams.keys()):
            try:
                await self.cleanup_team(team_id)
            except Exception as e:
                logger.warning("team_cleanup_error_during_shutdown", team_id=team_id, error=str(e))
                
        self.active_teams.clear()
        self.is_initialized = False
        
        logger.info("team_orchestrator_shutdown_completed")


# Global orchestrator instance
team_orchestrator = TeamOrchestrator()