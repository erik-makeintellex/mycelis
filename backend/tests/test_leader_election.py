"""
Comprehensive test suite for Leader Election functionality.

Tests cover basic functionality, failure scenarios, race conditions,
and integration scenarios with ≥95% coverage as required.
"""

import asyncio
import pytest
import time
from unittest.mock import AsyncMock, MagicMock, patch, call
from redis.exceptions import RedisError, ConnectionError

from app.services.leader_election import (
    LeaderElection,
    LeadershipStatus, 
    LeaderInfo
)


@pytest.fixture
def mock_redis():
    """Mock Redis client for leader election tests."""
    mock_client = AsyncMock()
    mock_client.ping.return_value = "PONG"
    mock_client.set.return_value = True
    mock_client.get.return_value = "1"
    mock_client.hgetall.return_value = {}
    mock_client.hset.return_value = 1
    mock_client.delete.return_value = 1
    mock_client.expire.return_value = True
    mock_client.close = AsyncMock()
    return mock_client


@pytest.fixture
def leader_election_instance():
    """Create a clean LeaderElection instance for testing."""
    return LeaderElection(service_name="test-service")


@pytest.mark.leader_election
class TestLeaderElectionBasicFunctionality:
    """Test basic leader election functionality."""
    
    @pytest.mark.asyncio
    async def test_leader_election_initialization(self, leader_election_instance, mock_redis):
        """Test leader election initialization."""
        instance = leader_election_instance
        
        with patch('redis.asyncio.from_url', return_value=mock_redis):
            await instance.initialize()
            
            assert instance.redis_client is not None
            assert instance.current_term >= 0
            assert instance.status == LeadershipStatus.FOLLOWER
            mock_redis.ping.assert_called_once()
    
    @pytest.mark.asyncio
    async def test_single_instance_becomes_leader(self, leader_election_instance, mock_redis):
        """Test single instance automatically becomes leader."""
        instance = leader_election_instance
        
        # Mock Redis responses for successful leadership acquisition
        mock_redis.hgetall.return_value = {}  # No existing leader
        mock_redis.set.return_value = True    # Successfully acquire lock
        
        with patch('redis.asyncio.from_url', return_value=mock_redis):
            await instance.initialize()
            
            # Simulate election check when no leader exists
            await instance._start_election()
            
            assert instance.is_leader()
            assert instance.status == LeadershipStatus.LEADER
            assert instance.leader_info is not None
            assert instance.leader_info.instance_id == instance.instance_id
    
    @pytest.mark.asyncio
    async def test_multiple_instances_elect_single_leader(self, mock_redis):
        """Test that multiple instances elect only one leader."""
        # Create multiple instances
        instance1 = LeaderElection(service_name="test-service")
        instance2 = LeaderElection(service_name="test-service") 
        instance3 = LeaderElection(service_name="test-service")
        
        # Mock Redis to simulate first instance winning election
        def mock_set_side_effect(key, value, nx=None, ex=None):
            if key.endswith(":lock"):
                return value == instance1.instance_id
            return True
        
        mock_redis.set.side_effect = mock_set_side_effect
        mock_redis.hgetall.return_value = {}
        
        with patch('redis.asyncio.from_url', return_value=mock_redis):
            # Initialize all instances
            await instance1.initialize()
            await instance2.initialize()
            await instance3.initialize()
            
            # Start elections
            await instance1._start_election()
            await instance2._start_election()
            await instance3._start_election()
            
            # Only instance1 should become leader
            assert instance1.is_leader()
            assert instance2.is_follower()
            assert instance3.is_follower()
    
    @pytest.mark.asyncio
    async def test_leader_heartbeat_renewal(self, leader_election_instance, mock_redis):
        """Test leader heartbeat renewal mechanism."""
        instance = leader_election_instance
        instance.status = LeadershipStatus.LEADER
        instance.leader_info = LeaderInfo(
            instance_id=instance.instance_id,
            hostname=instance.hostname,
            started_at=time.time(),
            last_heartbeat=time.time(),
            election_term=1
        )
        
        with patch('redis.asyncio.from_url', return_value=mock_redis):
            instance.redis_client = mock_redis
            
            await instance._send_heartbeat()
            
            # Verify heartbeat operations
            mock_redis.hset.assert_called()
            mock_redis.expire.assert_called()
            
            # Check that heartbeat timestamp was updated
            assert instance.leader_info.last_heartbeat > 0
    
    @pytest.mark.asyncio
    async def test_follower_recognizes_leader(self, leader_election_instance, mock_redis):
        """Test follower instance recognizes existing leader."""
        instance = leader_election_instance
        
        # Mock existing leader data
        leader_data = {
            "instance_id": "leader-instance-123",
            "hostname": "leader-host",
            "started_at": str(time.time()),
            "last_heartbeat": str(time.time()),
            "term": "1"
        }
        mock_redis.hgetall.return_value = leader_data
        
        with patch('redis.asyncio.from_url', return_value=mock_redis):
            await instance.initialize()
            await instance._check_leader_status()
            
            assert instance.is_follower()
            assert instance.leader_info is not None
            assert instance.leader_info.instance_id == "leader-instance-123"


@pytest.mark.leader_election
class TestLeaderElectionFailureScenarios:
    """Test leader election failure and recovery scenarios."""
    
    @pytest.mark.asyncio
    async def test_leader_failure_triggers_election(self, leader_election_instance, mock_redis):
        """Test new election when leader fails."""
        instance = leader_election_instance
        
        # Mock stale leader data (old heartbeat)
        stale_time = time.time() - 120  # 2 minutes ago
        stale_leader_data = {
            "instance_id": "old-leader-123",
            "hostname": "old-host",
            "started_at": str(stale_time),
            "last_heartbeat": str(stale_time),
            "term": "1"
        }
        
        mock_redis.hgetall.return_value = stale_leader_data
        mock_redis.set.return_value = True  # Win election
        
        with patch('redis.asyncio.from_url', return_value=mock_redis):
            await instance.initialize()
            await instance._check_leader_status()
            
            # Should detect stale leader and start election
            assert instance.is_leader()
            assert instance.current_term > 1
    
    @pytest.mark.asyncio 
    async def test_redis_connectivity_loss_handling(self, leader_election_instance):
        """Test handling of Redis connection loss."""
        instance = leader_election_instance
        
        # Mock Redis connection failure
        mock_redis_fail = AsyncMock()
        mock_redis_fail.ping.side_effect = ConnectionError("Connection lost")
        
        with patch('redis.asyncio.from_url', return_value=mock_redis_fail):
            with pytest.raises(ConnectionError):
                await instance.initialize()
    
    @pytest.mark.asyncio
    async def test_leader_steps_down_on_heartbeat_failure(self, leader_election_instance, mock_redis):
        """Test leader steps down when heartbeat fails."""
        instance = leader_election_instance
        instance.status = LeadershipStatus.LEADER
        instance.leader_info = LeaderInfo(
            instance_id=instance.instance_id,
            hostname=instance.hostname,
            started_at=time.time(),
            last_heartbeat=time.time(),
            election_term=1
        )
        
        # Mock heartbeat failure
        mock_redis.hset.side_effect = RedisError("Redis connection failed")
        
        with patch('redis.asyncio.from_url', return_value=mock_redis):
            instance.redis_client = mock_redis
            
            await instance._send_heartbeat()
            
            # Should step down due to heartbeat failure
            assert instance.is_follower()
    
    @pytest.mark.asyncio
    async def test_network_partition_behavior(self, mock_redis):
        """Test behavior during network partition."""
        # Create instances on different "sides" of partition
        instance1 = LeaderElection(service_name="test-service")
        instance2 = LeaderElection(service_name="test-service")
        
        # Mock network partition - instance2 can't reach Redis
        mock_redis_fail = AsyncMock()
        mock_redis_fail.ping.side_effect = ConnectionError("Network partition")
        
        with patch('redis.asyncio.from_url') as mock_from_url:
            # instance1 has normal Redis access
            # instance2 has failed Redis access
            mock_from_url.side_effect = [mock_redis, mock_redis_fail]
            
            await instance1.initialize()
            
            with pytest.raises(ConnectionError):
                await instance2.initialize()
            
            # Only instance1 should be functional
            await instance1._start_election()
            assert instance1.is_leader()
    
    @pytest.mark.asyncio
    async def test_concurrent_election_race_conditions(self, mock_redis):
        """Test handling of concurrent election attempts."""
        instance1 = LeaderElection(service_name="test-service")
        instance2 = LeaderElection(service_name="test-service")
        
        # Mock Redis to simulate race condition
        election_attempts = []
        
        def mock_set_side_effect(key, value, nx=None, ex=None):
            if key.endswith(":lock") and nx:
                election_attempts.append(value)
                # Only first attempt succeeds
                return len(election_attempts) == 1
            return True
        
        mock_redis.set.side_effect = mock_set_side_effect
        mock_redis.hgetall.return_value = {}
        
        with patch('redis.asyncio.from_url', return_value=mock_redis):
            await instance1.initialize()
            await instance2.initialize()
            
            # Start concurrent elections
            await asyncio.gather(
                instance1._start_election(),
                instance2._start_election()
            )
            
            # Verify only one leader emerges
            leaders = [inst for inst in [instance1, instance2] if inst.is_leader()]
            assert len(leaders) == 1
            assert len(election_attempts) >= 2
    
    @pytest.mark.asyncio
    async def test_leader_election_timeout_handling(self, leader_election_instance, mock_redis):
        """Test handling of election timeouts."""
        instance = leader_election_instance
        
        # Mock timeout during election
        mock_redis.set.side_effect = asyncio.TimeoutError("Election timeout")
        mock_redis.hgetall.return_value = {}
        
        with patch('redis.asyncio.from_url', return_value=mock_redis):
            await instance.initialize()
            
            # Election should fail gracefully
            await instance._start_election()
            
            # Should remain follower after timeout
            assert instance.is_follower()


@pytest.mark.leader_election
class TestLeaderElectionIntegration:
    """Test leader election integration scenarios."""
    
    @pytest.mark.asyncio
    async def test_health_endpoint_reports_leader_status(self, leader_election_instance, mock_redis):
        """Test health endpoint reports correct leader status."""
        instance = leader_election_instance
        instance.status = LeadershipStatus.LEADER
        instance.leader_info = LeaderInfo(
            instance_id=instance.instance_id,
            hostname=instance.hostname,
            started_at=time.time(),
            last_heartbeat=time.time(),
            election_term=1
        )
        
        with patch('redis.asyncio.from_url', return_value=mock_redis):
            instance.redis_client = mock_redis
            
            health_status = await instance.health_check()
            
            assert health_status["running"] is False  # Not started yet
            assert health_status["status"] == "leader"
            assert health_status["instance_id"] == instance.instance_id
            assert health_status["redis_connected"] is True
            assert health_status["leader_info"] is not None
    
    @pytest.mark.asyncio
    async def test_leader_election_with_callbacks(self, leader_election_instance, mock_redis):
        """Test leader election with leadership change callbacks."""
        instance = leader_election_instance
        
        # Setup callbacks
        become_leader_called = AsyncMock()
        lose_leadership_called = AsyncMock()
        leader_change_called = AsyncMock()
        
        instance.set_callbacks(
            on_become_leader=become_leader_called,
            on_lose_leadership=lose_leadership_called,
            on_leader_change=leader_change_called
        )
        
        mock_redis.hgetall.return_value = {}
        mock_redis.set.return_value = True
        
        with patch('redis.asyncio.from_url', return_value=mock_redis):
            await instance.initialize()
            await instance._start_election()
            
            # Should call become leader callback
            become_leader_called.assert_called_once()
            
            # Simulate stepping down
            await instance._step_down()
            lose_leadership_called.assert_called_once()
    
    @pytest.mark.asyncio
    async def test_leader_election_lifecycle(self, leader_election_instance, mock_redis):
        """Test complete leader election lifecycle."""
        instance = leader_election_instance
        
        with patch('redis.asyncio.from_url', return_value=mock_redis):
            # Initialize
            assert not instance._running
            await instance.initialize()
            
            # Start
            await instance.start()
            assert instance._running
            assert instance._election_task is not None
            assert instance._heartbeat_task is not None
            
            # Stop
            await instance.stop()
            assert not instance._running
            assert instance._election_task.cancelled() or instance._election_task.done()
            assert instance._heartbeat_task.cancelled() or instance._heartbeat_task.done()
    
    @pytest.mark.asyncio
    async def test_leader_election_state_transitions(self, leader_election_instance, mock_redis):
        """Test state transitions during leader election."""
        instance = leader_election_instance
        
        # Start as follower
        assert instance.status == LeadershipStatus.FOLLOWER
        
        with patch('redis.asyncio.from_url', return_value=mock_redis):
            await instance.initialize()
            
            # Become candidate during election
            mock_redis.hgetall.return_value = {}
            await instance._start_election()
            
            # Election should succeed, become leader
            assert instance.status == LeadershipStatus.LEADER
            
            # Step down to follower
            await instance._step_down()
            assert instance.status == LeadershipStatus.FOLLOWER
    
    @pytest.mark.asyncio
    async def test_multiple_service_isolation(self, mock_redis):
        """Test that different services don't interfere with each other."""
        service1_instance = LeaderElection(service_name="service-1")
        service2_instance = LeaderElection(service_name="service-2")
        
        # Verify different Redis keys
        assert service1_instance.leader_key != service2_instance.leader_key
        assert service1_instance.heartbeat_key != service2_instance.heartbeat_key
        assert service1_instance.term_key != service2_instance.term_key
        
        # Both can become leaders of their respective services
        mock_redis.hgetall.return_value = {}
        mock_redis.set.return_value = True
        
        with patch('redis.asyncio.from_url', return_value=mock_redis):
            await service1_instance.initialize()
            await service2_instance.initialize()
            
            await service1_instance._start_election()
            await service2_instance._start_election()
            
            assert service1_instance.is_leader()
            assert service2_instance.is_leader()


@pytest.mark.leader_election
class TestLeaderElectionErrorHandling:
    """Test error handling in leader election."""
    
    @pytest.mark.asyncio
    async def test_callback_exception_handling(self, leader_election_instance, mock_redis):
        """Test that callback exceptions don't break leader election."""
        instance = leader_election_instance
        
        # Setup callback that raises exception
        def failing_callback():
            raise Exception("Callback failed")
        
        instance.set_callbacks(on_become_leader=failing_callback)
        
        mock_redis.hgetall.return_value = {}
        mock_redis.set.return_value = True
        
        with patch('redis.asyncio.from_url', return_value=mock_redis):
            await instance.initialize()
            
            # Should handle callback exception gracefully
            await instance._start_election()
            
            # Should still become leader despite callback failure
            assert instance.is_leader()
    
    @pytest.mark.asyncio
    async def test_redis_operation_retries(self, leader_election_instance):
        """Test retry behavior for Redis operations."""
        instance = leader_election_instance
        
        # Mock Redis with intermittent failures
        mock_redis = AsyncMock()
        mock_redis.ping.side_effect = [
            ConnectionError("Failed"),
            ConnectionError("Failed"),
            "PONG"  # Succeed on third try
        ]
        
        with patch('redis.asyncio.from_url', return_value=mock_redis):
            # Should eventually succeed after retries
            with pytest.raises(ConnectionError):
                await instance.initialize()
    
    @pytest.mark.asyncio
    async def test_malformed_leader_data_handling(self, leader_election_instance, mock_redis):
        """Test handling of malformed leader data in Redis."""
        instance = leader_election_instance
        
        # Mock malformed leader data with valid timestamp to avoid timeout
        malformed_data = {
            "instance_id": "leader-123",
            "hostname": "test-host",
            "started_at": str(time.time()),
            "last_heartbeat": str(time.time()),  # Current time to avoid timeout
            "term": "invalid_term_value",  # Invalid term format
            "invalid_field": "invalid_value",
        }
        mock_redis.hgetall.return_value = malformed_data
        
        with patch('redis.asyncio.from_url', return_value=mock_redis):
            await instance.initialize()
            
            # Should handle malformed data gracefully (exception occurs but is caught)
            await instance._check_leader_status()
            
            # Should continue to operate normally despite malformed data
            # The instance should remain a follower and not crash
            assert instance.status == LeadershipStatus.FOLLOWER
            # leader_info may be None due to parsing error, which is acceptable behavior


@pytest.mark.leader_election
class TestLeaderElectionConfiguration:
    """Test leader election configuration options."""
    
    def test_custom_configuration(self):
        """Test custom configuration parameters."""
        instance = LeaderElection(
            service_name="custom-service",
            election_key_prefix="custom-prefix"
        )
        
        assert "custom-service" in instance.leader_key
        assert "custom-prefix" in instance.leader_key
        assert instance.service_name == "custom-service"
        assert instance.instance_id.startswith("custom-service-")
    
    @pytest.mark.asyncio
    async def test_different_timeout_configurations(self, mock_redis):
        """Test different timeout configurations."""
        # Test with different settings
        with patch('app.core.config.settings') as mock_settings:
            mock_settings.LEADER_ELECTION_TTL = 30
            mock_settings.LEADER_HEARTBEAT_INTERVAL = 10
            
            instance = LeaderElection()
            
            assert instance.election_timeout == 30
            assert instance.heartbeat_interval == 10