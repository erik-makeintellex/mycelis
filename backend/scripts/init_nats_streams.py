#!/usr/bin/env python3
"""
Initialize NATS JetStream streams required for the MYCELIS platform.

This script creates the necessary streams for:
- Task management (task.start, task.complete)
- Agent communication (agent.ready)
- Guardian monitoring (all subjects)
"""

import asyncio
import sys
import os

# Add the backend directory to the Python path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

import nats
from nats.js import JetStreamContext
from app.core.config import settings
from app.core.logging import get_logger

logger = get_logger(__name__)

STREAM_CONFIGS = [
    {
        "name": "TASKS",
        "subjects": ["task.>"],
        "retention": "limits",
        "max_age": 7 * 24 * 60 * 60,  # 7 days in seconds
        "max_msgs": 10000,
        "storage": "file"
    },
    {
        "name": "AGENTS",
        "subjects": ["agent.>"],
        "retention": "limits",
        "max_age": 24 * 60 * 60,  # 1 day in seconds
        "max_msgs": 1000,
        "storage": "file"
    },
    {
        "name": "MYCELIS_ALL",
        "subjects": ["mycelis.>"],
        "retention": "limits",
        "max_age": 7 * 24 * 60 * 60,  # 7 days in seconds
        "max_msgs": 50000,
        "storage": "file"
    }
]

async def init_streams():
    """Initialize all required NATS streams."""
    try:
        logger.info("nats_stream_initialization_starting")

        # Connect to NATS
        nc = await nats.connect(settings.NATS_URL)
        js = nc.jetstream()

        for stream_config in STREAM_CONFIGS:
            try:
                # Check if stream already exists
                stream_info = await js.stream_info(stream_config["name"])
                logger.info(
                    "nats_stream_exists",
                    stream_name=stream_config["name"],
                    messages=stream_info.state.messages,
                    bytes=stream_info.state.bytes
                )
            except:
                # Stream doesn't exist, create it
                logger.info(
                    "nats_stream_creating",
                    stream_name=stream_config["name"],
                    subjects=stream_config["subjects"]
                )

                stream_info = await js.add_stream(
                    name=stream_config["name"],
                    subjects=stream_config["subjects"],
                    retention=stream_config["retention"],
                    max_age=stream_config["max_age"],
                    max_msgs=stream_config["max_msgs"],
                    storage=stream_config["storage"]
                )

                logger.info(
                    "nats_stream_created",
                    stream_name=stream_config["name"],
                    subjects=stream_config["subjects"]
                )

        await nc.close()
        logger.info("nats_stream_initialization_completed")
        return True

    except Exception as e:
        logger.error(
            "nats_stream_initialization_failed",
            error=str(e),
            error_type=type(e).__name__
        )
        return False

async def main():
    """Main entry point."""
    success = await init_streams()
    sys.exit(0 if success else 1)

if __name__ == "__main__":
    asyncio.run(main())