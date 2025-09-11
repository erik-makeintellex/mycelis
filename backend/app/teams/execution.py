"""
Task Execution Engine for AI Teams in MYCELIS Platform.

Handles the execution of individual workflow steps, agent coordination,
and task state management. Provides the runtime environment for AI Teams
to execute their defined workflows.
"""

import asyncio
import time
from typing import Dict, List, Optional, Any, Set
from enum import Enum
from dataclasses import dataclass

from app.core.logging import get_logger
from app.cal.client import CALClient
from app.cal.models import AIRequest, ChatMessage

from .definitions import TeamDefinition, WorkflowStep, WorkflowStepType, AgentDefinition

logger = get_logger(__name__)


class StepStatus(str, Enum):
    """Workflow step execution status."""
    PENDING = "pending"
    READY = "ready"
    EXECUTING = "executing"
    COMPLETED = "completed"
    FAILED = "failed"
    SKIPPED = "skipped"


@dataclass
class StepExecution:
    """Execution state for a workflow step."""
    step: WorkflowStep
    status: StepStatus = StepStatus.PENDING
    started_at: Optional[float] = None
    completed_at: Optional[float] = None
    error_message: Optional[str] = None
    outputs: Dict[str, Any] = None
    retry_count: int = 0
    
    def __post_init__(self):
        if self.outputs is None:
            self.outputs = {}
            
    @property
    def duration_seconds(self) -> Optional[float]:
        """Get step execution duration."""
        if not self.started_at:
            return None
        end_time = self.completed_at or time.time()
        return end_time - self.started_at


class TaskExecutionEngine:
    """
    Execution engine for AI Team workflows.
    
    Manages the execution of workflow steps, coordinates agents,
    and handles task state transitions.
    """
    
    def __init__(self, team_definition: TeamDefinition, cal_client: CALClient):
        self.team_definition = team_definition
        self.cal_client = cal_client
        
        # Execution state
        self.step_executions: Dict[str, StepExecution] = {}
        self.global_context: Dict[str, Any] = {}
        self.is_cancelled = False
        
        # Initialize step executions
        for step in team_definition.workflow:
            self.step_executions[step.id] = StepExecution(step)
            
    async def execute_workflow(
        self,
        task_input: Dict[str, Any],
        task_context: Dict[str, Any]
    ) -> Dict[str, Any]:
        """
        Execute the complete workflow for the team.
        
        Args:
            task_input: Input parameters for the task
            task_context: Additional context from team deployment
            
        Returns:
            Dict containing workflow execution results
        """
        logger.info(
            "workflow_execution_started",
            team_id=self.team_definition.id,
            team_name=self.team_definition.name
        )
        
        try:
            # Initialize execution context
            self.global_context = {
                **task_context,
                **task_input,
                "team_definition": self.team_definition.dict(),
                "execution_started_at": time.time()
            }
            
            # Execute workflow steps
            await self._execute_workflow_steps()
            
            # Collect final results
            results = self._collect_workflow_results()
            
            logger.info(
                "workflow_execution_completed",
                team_id=self.team_definition.id,
                total_steps=len(self.step_executions),
                completed_steps=sum(1 for s in self.step_executions.values() if s.status == StepStatus.COMPLETED)
            )
            
            return results
            
        except Exception as e:
            logger.error(
                "workflow_execution_failed",
                team_id=self.team_definition.id,
                error=str(e),
                error_type=type(e).__name__
            )
            raise
            
    async def _execute_workflow_steps(self):
        """Execute all workflow steps according to their dependencies."""
        completed_steps: Set[str] = set()
        max_iterations = len(self.step_executions) * 2  # Prevent infinite loops
        iteration = 0
        
        while len(completed_steps) < len(self.step_executions) and iteration < max_iterations:
            if self.is_cancelled:
                logger.info("workflow_execution_cancelled", team_id=self.team_definition.id)
                break
                
            # Find steps ready to execute
            ready_steps = self._get_ready_steps(completed_steps)
            
            if not ready_steps:
                # Check for blocked workflow
                pending_steps = [s for s in self.step_executions.values() if s.status == StepStatus.PENDING]
                if pending_steps:
                    logger.error(
                        "workflow_blocked",
                        team_id=self.team_definition.id,
                        pending_steps=[s.step.id for s in pending_steps]
                    )
                    raise RuntimeError("Workflow blocked - no steps can proceed")
                break
                
            # Execute ready steps
            if ready_steps:
                await self._execute_step_batch(ready_steps)
                
                # Update completed steps
                for step_id in ready_steps:
                    execution = self.step_executions[step_id]
                    if execution.status in [StepStatus.COMPLETED, StepStatus.SKIPPED]:
                        completed_steps.add(step_id)
                        
            iteration += 1
            
        if iteration >= max_iterations:
            raise RuntimeError(f"Workflow execution exceeded maximum iterations ({max_iterations})")
            
    def _get_ready_steps(self, completed_steps: Set[str]) -> List[str]:
        """Get list of steps ready for execution."""
        ready_steps = []
        
        for step_id, execution in self.step_executions.items():
            if execution.status != StepStatus.PENDING:
                continue
                
            # Check if all prerequisites are completed
            prerequisites_met = all(
                prereq in completed_steps 
                for prereq in execution.step.prerequisites
            )
            
            if prerequisites_met:
                execution.status = StepStatus.READY
                ready_steps.append(step_id)
                
        return ready_steps
        
    async def _execute_step_batch(self, step_ids: List[str]):
        """Execute a batch of steps, handling parallel vs sequential execution."""
        
        # Group steps by execution type
        parallel_steps = []
        sequential_steps = []
        
        for step_id in step_ids:
            execution = self.step_executions[step_id]
            if execution.step.step_type == WorkflowStepType.PARALLEL:
                parallel_steps.append(step_id)
            else:
                sequential_steps.append(step_id)
                
        # Execute parallel steps concurrently
        if parallel_steps:
            tasks = [self._execute_single_step(step_id) for step_id in parallel_steps]
            await asyncio.gather(*tasks, return_exceptions=True)
            
        # Execute sequential steps one by one
        for step_id in sequential_steps:
            if self.is_cancelled:
                break
            await self._execute_single_step(step_id)
            
    async def _execute_single_step(self, step_id: str):
        """Execute a single workflow step."""
        execution = self.step_executions[step_id]
        step = execution.step
        
        logger.info(
            "step_execution_started",
            team_id=self.team_definition.id,
            step_id=step_id,
            step_name=step.name
        )
        
        execution.status = StepStatus.EXECUTING
        execution.started_at = time.time()
        
        try:
            # Handle different step types
            if step.step_type == WorkflowStepType.CONDITIONAL:
                result = await self._execute_conditional_step(step)
            elif step.step_type == WorkflowStepType.LOOP:
                result = await self._execute_loop_step(step)
            elif step.step_type == WorkflowStepType.HUMAN_REVIEW:
                result = await self._execute_human_review_step(step)
            else:
                # Standard step execution
                result = await self._execute_standard_step(step)
                
            execution.outputs = result
            execution.status = StepStatus.COMPLETED
            execution.completed_at = time.time()
            
            # Update global context with outputs
            for output_key, output_value in result.items():
                self.global_context[f"{step_id}_{output_key}"] = output_value
                
            logger.info(
                "step_execution_completed",
                team_id=self.team_definition.id,
                step_id=step_id,
                duration_seconds=execution.duration_seconds
            )
            
        except Exception as e:
            execution.status = StepStatus.FAILED
            execution.error_message = str(e)
            execution.completed_at = time.time()
            
            logger.error(
                "step_execution_failed",
                team_id=self.team_definition.id,
                step_id=step_id,
                error=str(e),
                retry_count=execution.retry_count
            )
            
            # Handle retries
            if execution.retry_count < step.max_retries:
                execution.retry_count += 1
                execution.status = StepStatus.READY
                logger.info(
                    "step_execution_retrying",
                    step_id=step_id,
                    retry_attempt=execution.retry_count
                )
            else:
                if step.failure_handling == "continue":
                    execution.status = StepStatus.SKIPPED
                    logger.warning("step_execution_skipped_after_failure", step_id=step_id)
                else:
                    raise RuntimeError(f"Step {step_id} failed after {step.max_retries} retries: {str(e)}")
                    
    async def _execute_standard_step(self, step: WorkflowStep) -> Dict[str, Any]:
        """Execute a standard workflow step with assigned agents."""
        
        # Prepare step inputs
        step_inputs = self._prepare_step_inputs(step)
        
        # Execute with each assigned agent
        agent_results = {}
        
        for agent_id in step.assigned_agents:
            agent = self.team_definition.get_agent(agent_id)
            if not agent:
                raise ValueError(f"Agent {agent_id} not found in team definition")
                
            agent_result = await self._execute_agent_task(agent, step, step_inputs)
            agent_results[agent_id] = agent_result
            
        # Combine agent results based on step requirements
        combined_result = self._combine_agent_results(step, agent_results)
        
        return combined_result
        
    async def _execute_agent_task(
        self,
        agent: AgentDefinition,
        step: WorkflowStep,
        inputs: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Execute a task using a specific agent."""
        
        logger.debug(
            "agent_task_started",
            agent_id=agent.id,
            step_id=step.id,
            model_id=agent.model_id
        )
        
        try:
            # Prepare agent prompt with context
            agent_prompt = self._prepare_agent_prompt(agent, step, inputs)
            
            # Create AI request
            request = AIRequest(
                model_id=agent.model_id,
                messages=[
                    ChatMessage(role="system", content=agent.system_prompt),
                    ChatMessage(role="user", content=agent_prompt)
                ],
                config=None  # Use model defaults for now
            )
            
            # Generate response using CAL
            response = await self.cal_client.generate(
                model_id=agent.model_id,
                messages=request.messages
            )
            
            # Parse agent response
            agent_result = {
                "agent_id": agent.id,
                "content": response.content,
                "usage": response.usage,
                "metadata": response.metadata,
                "completed_at": time.time()
            }
            
            logger.debug(
                "agent_task_completed",
                agent_id=agent.id,
                step_id=step.id,
                tokens_used=response.usage.get("total_tokens", 0)
            )
            
            return agent_result
            
        except Exception as e:
            logger.error(
                "agent_task_failed",
                agent_id=agent.id,
                step_id=step.id,
                error=str(e)
            )
            raise RuntimeError(f"Agent {agent.id} task failed: {str(e)}")
            
    def _prepare_step_inputs(self, step: WorkflowStep) -> Dict[str, Any]:
        """Prepare inputs for step execution from global context."""
        step_inputs = {}
        
        for input_req in step.input_requirements:
            if input_req in self.global_context:
                step_inputs[input_req] = self.global_context[input_req]
            else:
                logger.warning(
                    "step_input_missing",
                    step_id=step.id,
                    missing_input=input_req
                )
                
        return step_inputs
        
    def _prepare_agent_prompt(
        self,
        agent: AgentDefinition,
        step: WorkflowStep,
        inputs: Dict[str, Any]
    ) -> str:
        """Prepare the prompt for an agent based on step context."""
        
        prompt_parts = [
            f"Step: {step.name}",
            f"Description: {step.description}",
            ""
        ]
        
        if inputs:
            prompt_parts.extend([
                "Available inputs:",
                *[f"- {k}: {v}" for k, v in inputs.items()],
                ""
            ])
            
        if step.output_specifications:
            prompt_parts.extend([
                "Required outputs:",
                *[f"- {spec}" for spec in step.output_specifications],
                ""
            ])
            
        prompt_parts.append("Please complete this step according to your role and the requirements above.")
        
        return "\n".join(prompt_parts)
        
    def _combine_agent_results(self, step: WorkflowStep, agent_results: Dict[str, Any]) -> Dict[str, Any]:
        """Combine results from multiple agents for a step."""
        
        # Simple combination - can be enhanced with more sophisticated logic
        combined = {
            "step_id": step.id,
            "step_name": step.name,
            "agent_count": len(agent_results),
            "agent_results": agent_results,
            "combined_content": "",
            "metadata": {
                "execution_time": time.time(),
                "agents_used": list(agent_results.keys())
            }
        }
        
        # Concatenate agent content for simple steps
        content_parts = []
        for agent_id, result in agent_results.items():
            if isinstance(result, dict) and "content" in result:
                content_parts.append(f"## {agent_id.title()} Output:\n{result['content']}")
                
        combined["combined_content"] = "\n\n".join(content_parts)
        
        return combined
        
    async def _execute_conditional_step(self, step: WorkflowStep) -> Dict[str, Any]:
        """Execute a conditional workflow step."""
        # TODO: Implement conditional logic based on step.conditions
        logger.warning("conditional_step_not_implemented", step_id=step.id)
        return {"status": "skipped", "reason": "conditional steps not yet implemented"}
        
    async def _execute_loop_step(self, step: WorkflowStep) -> Dict[str, Any]:
        """Execute a loop workflow step."""
        # TODO: Implement loop logic based on step.loop_config
        logger.warning("loop_step_not_implemented", step_id=step.id)
        return {"status": "skipped", "reason": "loop steps not yet implemented"}
        
    async def _execute_human_review_step(self, step: WorkflowStep) -> Dict[str, Any]:
        """Execute a human review step."""
        # TODO: Implement human review interface
        logger.warning("human_review_step_not_implemented", step_id=step.id)
        return {"status": "skipped", "reason": "human review steps not yet implemented"}
        
    def _collect_workflow_results(self) -> Dict[str, Any]:
        """Collect final results from the workflow execution."""
        
        completed_steps = [
            execution for execution in self.step_executions.values()
            if execution.status == StepStatus.COMPLETED
        ]
        
        failed_steps = [
            execution for execution in self.step_executions.values()
            if execution.status == StepStatus.FAILED
        ]
        
        # Find final deliverable (usually the last step)
        final_deliverable = None
        if completed_steps:
            # Look for steps that produce final outputs
            for step in self.team_definition.workflow:
                if any("final" in spec.lower() for spec in step.output_specifications):
                    execution = self.step_executions.get(step.id)
                    if execution and execution.status == StepStatus.COMPLETED:
                        final_deliverable = execution.outputs
                        break
                        
            # Fallback to last completed step
            if not final_deliverable and completed_steps:
                final_deliverable = completed_steps[-1].outputs
                
        return {
            "team_id": self.team_definition.id,
            "team_name": self.team_definition.name,
            "execution_status": "completed" if not failed_steps else "partial",
            "total_steps": len(self.step_executions),
            "completed_steps": len(completed_steps),
            "failed_steps": len(failed_steps),
            "final_deliverable": final_deliverable,
            "step_results": {
                step_id: execution.outputs
                for step_id, execution in self.step_executions.items()
                if execution.outputs
            },
            "execution_summary": {
                "started_at": self.global_context.get("execution_started_at"),
                "completed_at": time.time(),
                "total_duration_seconds": time.time() - self.global_context.get("execution_started_at", time.time())
            }
        }
        
    async def cancel(self):
        """Cancel the workflow execution."""
        self.is_cancelled = True
        logger.info("workflow_execution_cancelled", team_id=self.team_definition.id)
        
    async def cleanup(self):
        """Clean up execution resources."""
        logger.info("execution_engine_cleanup", team_id=self.team_definition.id)
        self.global_context.clear()
        self.is_cancelled = False