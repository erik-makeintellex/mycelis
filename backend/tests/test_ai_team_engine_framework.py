"""
Demonstration tests for AI Team Engine testing framework.

These tests show how to use the new testing harnesses, performance utilities,
and failure injection framework for comprehensive AI Team Engine testing.
"""

import pytest
import asyncio
from tests.harnesses.ai_models import create_ollama_test_harness
from tests.harnesses.team_orchestration import TeamExecutionMocker, execute_executive_briefing_workflow
from tests.utils.performance import OrchestrationBenchmark, assert_response_time
from tests.utils.failure_injection import ServiceFailureInjector, database_connection_failure
from tests.fixtures.team_definitions import get_team_deployment_payload, get_task_assignment_payload


class TestAIModelHarness:
    """Test the AI model testing harness."""
    
    @pytest.mark.asyncio
    async def test_ollama_mock_responses(self, ai_model_harness):
        """Test that AI model harness provides consistent mock responses."""
        await ai_model_harness.start_mocking()
        
        try:
            # Get provider stats
            stats = ai_model_harness.get_provider_stats("ollama")
            assert stats["available_models"] == ["llama2:7b", "codellama:13b", "mixtral:8x7b"]
            
            # Check that no calls have been made yet
            assert stats["request_count"] == 0
            
        finally:
            ai_model_harness.stop_mocking()
    
    @pytest.mark.asyncio 
    async def test_ai_model_failure_simulation(self):
        """Test AI model failure scenarios."""
        harness = create_ollama_test_harness(failure_rate=1.0)  # Always fail
        await harness.start_mocking()
        
        try:
            # This should work since the harness is set up, 
            # but any actual requests would fail due to failure_rate=1.0
            assert "ollama" in harness.providers
            
        finally:
            harness.stop_mocking()


class TestTeamOrchestration:
    """Test the team orchestration harness."""
    
    @pytest.mark.asyncio
    async def test_executive_team_creation(self, team_orchestration_mocker):
        """Test creating and deploying an executive briefing team."""
        # Create team
        team = team_orchestration_mocker.create_executive_briefing_team()
        
        assert team.name == "Executive Briefing Team"
        assert len(team.agents) == 4
        assert team.status.value == "pending"
        
        # Deploy team
        success = await team_orchestration_mocker.deploy_team(team.team_id)
        assert success
        
        # Check team status
        status = team_orchestration_mocker.get_team_status(team.team_id)
        assert status["status"] == "deployed"
        assert len(status["agents"]) == 4
    
    @pytest.mark.asyncio
    async def test_task_execution_workflow(self, team_orchestration_mocker):
        """Test complete task execution workflow."""
        # Create and deploy team
        team = team_orchestration_mocker.create_executive_briefing_team()
        await team_orchestration_mocker.deploy_team(team.team_id)
        
        # Assign task
        task = await team_orchestration_mocker.assign_task(
            team.team_id,
            "Executive Briefing for TestCorp",
            "Create comprehensive analysis of TestCorp's market position"
        )
        
        assert task.title == "Executive Briefing for TestCorp"
        assert task.status.value == "queued"
        
        # Execute task
        result = await team_orchestration_mocker.execute_task(task.task_id)
        
        assert "execution_steps" in result
        assert "final_output" in result
        assert len(result["execution_steps"]) == 4  # Research, Analysis, Writing, QA
        
        # Check task completion
        task_status = team_orchestration_mocker.get_task_status(task.task_id)
        assert task_status["status"] == "completed"
        assert task_status["result"] is not None
    
    @pytest.mark.asyncio
    async def test_team_execution_stats(self, team_orchestration_mocker):
        """Test execution statistics collection."""
        # Create and deploy team
        team = team_orchestration_mocker.create_executive_briefing_team()
        await team_orchestration_mocker.deploy_team(team.team_id)
        
        # Execute task
        task = await team_orchestration_mocker.assign_task(
            team.team_id, "Test Task", "Test Description"
        )
        await team_orchestration_mocker.execute_task(task.task_id)
        
        # Get stats
        stats = team_orchestration_mocker.get_execution_stats()
        
        assert stats["teams"]["total"] == 1
        assert stats["teams"]["deployed"] == 1
        assert stats["teams"]["success_rate"] == 1.0
        assert stats["tasks"]["total"] == 1
        assert stats["tasks"]["completed"] == 1
        assert stats["tasks"]["success_rate"] == 1.0
        assert stats["average_task_duration"] > 0


class TestPerformanceBenchmarking:
    """Test performance benchmarking utilities."""
    
    @pytest.mark.asyncio
    async def test_performance_measurement(self, performance_benchmark):
        """Test performance measurement capabilities."""
        async with performance_benchmark.measure_operation("test_operation", test_param="value"):
            await asyncio.sleep(0.1)  # Simulate work
        
        stats = performance_benchmark.get_summary_stats()
        assert stats["count"] == 1
        assert stats["success_rate"] == 1.0
        assert stats["duration_stats"]["mean_ms"] >= 100  # At least 100ms due to sleep
    
    @pytest.mark.asyncio
    async def test_performance_requirements_assertion(self, performance_benchmark):
        """Test performance requirement assertions."""
        # Record a fast operation
        async with performance_benchmark.measure_operation("fast_op"):
            await asyncio.sleep(0.01)  # 10ms
        
        # This should pass
        performance_benchmark.assert_performance_requirements(max_duration_ms=50.0)
        
        # This should fail
        with pytest.raises(AssertionError):
            performance_benchmark.assert_performance_requirements(max_duration_ms=5.0)
    
    @pytest.mark.asyncio
    async def test_response_time_decorator(self):
        """Test response time decorator."""
        @assert_response_time(100.0)  # Max 100ms
        async def timed_operation():
            await asyncio.sleep(0.05)  # 50ms - should pass
        
        await timed_operation()


class TestFailureInjection:
    """Test failure injection framework."""
    
    @pytest.mark.asyncio
    async def test_database_failure_injection(self, failure_injector):
        """Test database failure injection."""
        scenario = database_connection_failure(probability=1.0)
        failure_injector.register_scenario(scenario)
        
        # Test that failure injection is set up
        assert scenario.name in failure_injector.failure_scenarios
        assert failure_injector.failure_scenarios[scenario.name].probability == 1.0


class TestFixturesAndTemplates:
    """Test fixture data and team templates."""
    
    def test_team_deployment_payload(self, sample_team_deployment_payload):
        """Test team deployment payload fixture."""
        payload = sample_team_deployment_payload
        
        assert payload["team_name"] == "Executive Briefing Team"
        assert payload["team_type"] == "executive_briefing"
        assert len(payload["agents"]) == 4
        assert "capabilities" in payload
        assert payload["configuration"]["company_context"] == "TestCorp"
    
    def test_task_assignment_payload(self, sample_task_assignment_payload):
        """Test task assignment payload fixture."""
        payload = sample_task_assignment_payload
        
        assert "title" in payload
        assert "description" in payload
        assert payload["priority"] == "normal"
        assert payload["context"]["company_name"] == "TestCorp"


class TestFrameworkIntegration:
    """Test integration of multiple framework components."""
    
    @pytest.mark.asyncio
    async def test_complete_workflow_with_performance_tracking(
        self,
        team_orchestration_mocker,
        performance_benchmark
    ):
        """Test complete workflow with performance tracking."""
        
        # Measure team deployment
        async with performance_benchmark.measure_operation("team_deployment"):
            team = team_orchestration_mocker.create_executive_briefing_team()
            await team_orchestration_mocker.deploy_team(team.team_id)
        
        # Measure task execution
        async with performance_benchmark.measure_operation("task_execution"):
            task = await team_orchestration_mocker.assign_task(
                team.team_id, "Performance Test Task", "Test task for performance measurement"
            )
            await team_orchestration_mocker.execute_task(task.task_id)
        
        # Verify performance metrics
        stats = performance_benchmark.get_summary_stats()
        assert stats["count"] == 2
        assert "team_deployment" in stats["operations"]
        assert "task_execution" in stats["operations"]
        
        # Verify successful execution
        execution_stats = team_orchestration_mocker.get_execution_stats()
        assert execution_stats["teams"]["success_rate"] == 1.0
        assert execution_stats["tasks"]["success_rate"] == 1.0
    
    @pytest.mark.asyncio 
    async def test_end_to_end_executive_briefing_workflow(self):
        """Test end-to-end executive briefing workflow using convenience function."""
        result = await execute_executive_briefing_workflow("TestCorp")
        
        # Verify complete workflow result structure
        assert "team" in result
        assert "task" in result
        assert "execution_result" in result
        assert "stats" in result
        
        # Verify team was deployed successfully
        assert result["team"]["status"] == "deployed"
        
        # Verify task was completed successfully
        assert result["task"]["status"] == "completed"
        assert result["task"]["result"] is not None
        
        # Verify execution steps
        execution_result = result["execution_result"]
        assert len(execution_result["execution_steps"]) == 4
        assert "final_output" in execution_result
        assert execution_result["final_output"]["output_type"] == "executive_brief"
        
        # Verify stats
        assert result["stats"]["teams"]["success_rate"] == 1.0
        assert result["stats"]["tasks"]["success_rate"] == 1.0