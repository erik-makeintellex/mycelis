"""
Redis-based Leader Election for Horizontal Scaling.

Implements distributed leader election with heartbeat monitoring and automatic failover.
Ensures only one instance handles scheduled tasks and system-wide operations.
"""

import asyncio
import socket
import time
import uuid
from typing import Optional, Callable, Any
from dataclasses import dataclass
from enum import Enum

import redis.asyncio as redis
from redis.exceptions import RedisError

from app.core.config import settings
from app.core.logging import get_logger, PerformanceTimer

logger = get_logger(__name__)


class LeadershipStatus(Enum):
    """Leadership status enumeration."""
    FOLLOWER = "follower"
    CANDIDATE = "candidate"
    LEADER = "leader"


@dataclass
class LeaderInfo:
    """Information about the current leader."""
    instance_id: str
    hostname: str
    started_at: float
    last_heartbeat: float
    election_term: int


class LeaderElection:
    """
    Redis-based leader election with automatic failover.
    
    Implements a simplified Raft-like consensus algorithm for leader election
    with periodic heartbeats and automatic failover on leader failure.
    """
    
    def __init__(
        self,
        service_name: str = "mycelis-backend",
        election_key_prefix: str = "leader_election",
    ):
        self.service_name = service_name
        self.instance_id = f"{service_name}-{uuid.uuid4().hex[:8]}"
        self.hostname = socket.gethostname()
        
        # Redis keys
        self.leader_key = f"{election_key_prefix}:{service_name}:leader"
        self.heartbeat_key = f"{election_key_prefix}:{service_name}:heartbeat"
        self.term_key = f"{election_key_prefix}:{service_name}:term"
        
        # Election configuration
        self.election_timeout = settings.LEADER_ELECTION_TTL
        self.heartbeat_interval = settings.LEADER_HEARTBEAT_INTERVAL
        
        # State
        self.status = LeadershipStatus.FOLLOWER
        self.current_term = 0
        self.leader_info: Optional[LeaderInfo] = None
        
        # Redis client
        self.redis_client: Optional[redis.Redis] = None
        
        # Background tasks
        self._heartbeat_task: Optional[asyncio.Task] = None
        self._election_task: Optional[asyncio.Task] = None
        self._running = False
        
        # Callbacks
        self._on_become_leader: Optional[Callable] = None
        self._on_lose_leadership: Optional[Callable] = None
        self._on_leader_change: Optional[Callable[[Optional[LeaderInfo]], Any]] = None
    
    async def initialize(self) -> None:
        """Initialize Redis connection and start election process."""
        if self.redis_client:
            return
        
        logger.info(
            "leader_election_initializing",
            instance_id=self.instance_id,
            hostname=self.hostname,
            service=self.service_name,
        )
        
        try:
            # Create Redis client with connection pooling
            self.redis_client = redis.from_url(
                settings.REDIS_URL,
                max_connections=settings.REDIS_MAX_CONNECTIONS,
                socket_timeout=settings.REDIS_SOCKET_TIMEOUT,
                socket_connect_timeout=settings.REDIS_CONNECTION_TIMEOUT,
                decode_responses=True,
                health_check_interval=30,
            )
            
            # Test connection
            await self.redis_client.ping()
            
            # Get current term
            term_str = await self.redis_client.get(self.term_key)
            self.current_term = int(term_str) if term_str else 0
            
            logger.info(
                "leader_election_initialized",
                instance_id=self.instance_id,
                current_term=self.current_term,
            )
            
        except Exception as e:
            logger.error(
                "leader_election_initialization_failed",
                error=str(e),
                instance_id=self.instance_id,
            )
            raise
    
    async def start(self) -> None:
        """Start the leader election process."""
        if self._running:
            return
        
        await self.initialize()
        
        self._running = True
        
        # Start background tasks
        self._election_task = asyncio.create_task(self._election_loop())
        self._heartbeat_task = asyncio.create_task(self._heartbeat_loop())
        
        logger.info(
            "leader_election_started",
            instance_id=self.instance_id,
            election_timeout=self.election_timeout,
            heartbeat_interval=self.heartbeat_interval,
        )
    
    async def stop(self) -> None:
        """Stop the leader election process."""
        if not self._running:
            return
        
        self._running = False
        
        logger.info(
            "leader_election_stopping",
            instance_id=self.instance_id,
            was_leader=self.is_leader(),
        )
        
        # Cancel background tasks
        if self._election_task:
            self._election_task.cancel()
            try:
                await self._election_task
            except asyncio.CancelledError:
                pass
        
        if self._heartbeat_task:
            self._heartbeat_task.cancel()
            try:
                await self._heartbeat_task
            except asyncio.CancelledError:
                pass
        
        # Step down if leader
        if self.is_leader():
            await self._step_down()
        
        # Close Redis connection
        if self.redis_client:
            await self.redis_client.close()
            self.redis_client = None
        
        logger.info(
            "leader_election_stopped",
            instance_id=self.instance_id,
        )
    
    def is_leader(self) -> bool:
        """Check if this instance is the current leader."""
        return self.status == LeadershipStatus.LEADER
    
    def is_follower(self) -> bool:
        """Check if this instance is a follower."""
        return self.status == LeadershipStatus.FOLLOWER
    
    def get_leader_info(self) -> Optional[LeaderInfo]:
        """Get information about the current leader."""
        return self.leader_info
    
    def set_callbacks(
        self,
        on_become_leader: Optional[Callable] = None,
        on_lose_leadership: Optional[Callable] = None,
        on_leader_change: Optional[Callable[[Optional[LeaderInfo]], Any]] = None,
    ) -> None:
        """
        Set callbacks for leadership events.
        
        Args:
            on_become_leader: Called when this instance becomes leader
            on_lose_leadership: Called when this instance loses leadership
            on_leader_change: Called when leader changes (with new leader info)
        """
        self._on_become_leader = on_become_leader
        self._on_lose_leadership = on_lose_leadership
        self._on_leader_change = on_leader_change
    
    async def _election_loop(self) -> None:
        """Main election loop."""
        while self._running:
            try:
                await self._check_leader_status()
                await asyncio.sleep(self.heartbeat_interval / 2)
                
            except asyncio.CancelledError:
                break
            except Exception as e:
                logger.error(
                    "leader_election_loop_error",
                    error=str(e),
                    instance_id=self.instance_id,
                )
                await asyncio.sleep(1)
    
    async def _heartbeat_loop(self) -> None:
        """Heartbeat loop for leader instances."""
        while self._running:
            try:
                if self.is_leader():
                    await self._send_heartbeat()
                
                await asyncio.sleep(self.heartbeat_interval)
                
            except asyncio.CancelledError:
                break
            except Exception as e:
                logger.error(
                    "leader_heartbeat_error",
                    error=str(e),
                    instance_id=self.instance_id,
                )
                await asyncio.sleep(1)
    
    async def _check_leader_status(self) -> None:
        """Check current leader status and initiate election if needed."""
        try:
            async with PerformanceTimer("leader_election_status_check", async_mode=True):
                # Get current leader info
                leader_data = await self.redis_client.hgetall(self.leader_key)
                
                if not leader_data:
                    # No leader, start election
                    await self._start_election()
                    return
                
                # Parse leader info
                current_leader = LeaderInfo(
                    instance_id=leader_data.get("instance_id", ""),
                    hostname=leader_data.get("hostname", ""),
                    started_at=float(leader_data.get("started_at", 0)),
                    last_heartbeat=float(leader_data.get("last_heartbeat", 0)),
                    election_term=int(leader_data.get("term", 0)),
                )
                
                # Check if leader is still alive
                now = time.time()
                if now - current_leader.last_heartbeat > self.election_timeout:
                    logger.warning(
                        "leader_timeout_detected",
                        leader_instance=current_leader.instance_id,
                        last_heartbeat_age=now - current_leader.last_heartbeat,
                        timeout_threshold=self.election_timeout,
                    )
                    await self._start_election()
                    return
                
                # Update leader info if changed
                if not self.leader_info or self.leader_info.instance_id != current_leader.instance_id:
                    old_leader = self.leader_info
                    self.leader_info = current_leader
                    
                    logger.info(
                        "leader_changed",
                        old_leader=old_leader.instance_id if old_leader else None,
                        new_leader=current_leader.instance_id,
                        term=current_leader.election_term,
                    )
                    
                    # Call leadership change callback
                    if self._on_leader_change:
                        try:
                            await self._on_leader_change(current_leader)
                        except Exception as e:
                            logger.error(
                                "leader_change_callback_failed",
                                error=str(e),
                            )
                
                # Check if we are the leader but our status is wrong
                if current_leader.instance_id == self.instance_id:
                    if not self.is_leader():
                        await self._become_leader(current_leader.election_term)
                else:
                    if self.is_leader():
                        await self._step_down()
                
        except RedisError as e:
            logger.error(
                "leader_election_redis_error",
                error=str(e),
                instance_id=self.instance_id,
            )
        except Exception as e:
            logger.error(
                "leader_election_check_error",
                error=str(e),
                instance_id=self.instance_id,
            )
    
    async def _start_election(self) -> None:
        """Start a new leader election."""
        self.current_term += 1
        self.status = LeadershipStatus.CANDIDATE
        
        logger.info(
            "leader_election_started",
            instance_id=self.instance_id,
            term=self.current_term,
        )
        
        try:
            # Try to acquire leadership with atomic operation
            now = time.time()
            leader_data = {
                "instance_id": self.instance_id,
                "hostname": self.hostname,
                "started_at": str(now),
                "last_heartbeat": str(now),
                "term": str(self.current_term),
            }
            
            # Use SET with NX (only if not exists) and EX (expiration)
            success = await self.redis_client.set(
                f"{self.leader_key}:lock",
                self.instance_id,
                nx=True,
                ex=self.election_timeout,
            )
            
            if success:
                # Won the election, update leader info
                await self.redis_client.hset(self.leader_key, mapping=leader_data)
                await self.redis_client.set(self.term_key, self.current_term)
                
                await self._become_leader(self.current_term)
            else:
                # Lost election, become follower
                self.status = LeadershipStatus.FOLLOWER
                logger.info(
                    "leader_election_lost",
                    instance_id=self.instance_id,
                    term=self.current_term,
                )
        
        except Exception as e:
            self.status = LeadershipStatus.FOLLOWER
            logger.error(
                "leader_election_failed",
                error=str(e),
                instance_id=self.instance_id,
                term=self.current_term,
            )
    
    async def _become_leader(self, term: int) -> None:
        """Transition to leader status."""
        if self.is_leader():
            return
        
        old_status = self.status
        self.status = LeadershipStatus.LEADER
        self.current_term = term
        
        # Create leader info
        now = time.time()
        self.leader_info = LeaderInfo(
            instance_id=self.instance_id,
            hostname=self.hostname,
            started_at=now,
            last_heartbeat=now,
            election_term=term,
        )
        
        logger.info(
            "leadership_acquired",
            instance_id=self.instance_id,
            term=term,
            previous_status=old_status.value,
        )
        
        # Call leadership callback
        if self._on_become_leader:
            try:
                await self._on_become_leader()
            except Exception as e:
                logger.error(
                    "become_leader_callback_failed",
                    error=str(e),
                )
    
    async def _step_down(self) -> None:
        """Step down from leader status."""
        if not self.is_leader():
            return
        
        logger.info(
            "leadership_stepping_down",
            instance_id=self.instance_id,
            term=self.current_term,
        )
        
        # Clean up leadership
        try:
            await self.redis_client.delete(f"{self.leader_key}:lock")
        except Exception as e:
            logger.warning(
                "leader_cleanup_failed",
                error=str(e),
                instance_id=self.instance_id,
            )
        
        self.status = LeadershipStatus.FOLLOWER
        
        # Call leadership loss callback
        if self._on_lose_leadership:
            try:
                await self._on_lose_leadership()
            except Exception as e:
                logger.error(
                    "lose_leadership_callback_failed",
                    error=str(e),
                )
    
    async def _send_heartbeat(self) -> None:
        """Send heartbeat as leader."""
        if not self.is_leader():
            return
        
        try:
            now = time.time()
            
            # Update heartbeat timestamp
            await self.redis_client.hset(
                self.leader_key,
                "last_heartbeat",
                str(now)
            )
            
            # Extend the lock
            await self.redis_client.expire(
                f"{self.leader_key}:lock",
                self.election_timeout
            )
            
            # Update local leader info
            if self.leader_info:
                self.leader_info.last_heartbeat = now
            
            logger.debug(
                "leader_heartbeat_sent",
                instance_id=self.instance_id,
                term=self.current_term,
            )
            
        except Exception as e:
            logger.error(
                "leader_heartbeat_failed",
                error=str(e),
                instance_id=self.instance_id,
            )
            # Step down on heartbeat failure
            await self._step_down()
    
    async def health_check(self) -> dict:
        """Get leader election health status."""
        try:
            # Check Redis connection
            await self.redis_client.ping()
            redis_connected = True
        except Exception:
            redis_connected = False
        
        return {
            "running": self._running,
            "status": self.status.value,
            "instance_id": self.instance_id,
            "hostname": self.hostname,
            "current_term": self.current_term,
            "leader_info": {
                "instance_id": self.leader_info.instance_id,
                "hostname": self.leader_info.hostname,
                "term": self.leader_info.election_term,
                "started_at": self.leader_info.started_at,
                "last_heartbeat": self.leader_info.last_heartbeat,
            } if self.leader_info else None,
            "redis_connected": redis_connected,
        }


# Global leader election instance
leader_election = LeaderElection()