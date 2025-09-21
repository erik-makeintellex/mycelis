"""
Guardian Logger - Audit Trail Generation and Management.

This module handles all audit logging functionality for the Guardian Agent system,
including JSONL file management, audit entry generation, and log rotation.
Maintains architectural compliance with focused logging responsibilities.
"""

import json
import os
from datetime import datetime
from pathlib import Path
from typing import Dict, Any, List

from app.core.config import settings
from app.core.logging import get_logger

logger = get_logger(__name__)


class GuardianLogger:
    """Audit logger for Guardian Agent security monitoring.

    This component manages all audit logging operations for the Guardian system,
    providing structured JSONL audit trails, log rotation, and audit data
    retrieval. It maintains architectural compliance by focusing solely on
    logging concerns without handling validation or subscription logic.

    Core Responsibilities:
    1. JSONL audit file management and initialization
    2. Structured audit entry generation and writing
    3. Audit log retrieval and querying
    4. Log rotation and retention management
    5. Audit trail integrity and security

    Architecture:
    - Single responsibility: audit logging only
    - JSONL format for structured audit data
    - File-based persistence with rotation support
    - Secure audit trail generation and management
    """

    def __init__(self):
        """Initialize the Guardian Logger."""
        self.audit_log_path = self._get_audit_log_path()
        self.entries_logged = 0
        self.log_file_size = 0
        self.initialization_time = None

        # Audit configuration
        self.max_log_size = 100 * 1024 * 1024  # 100MB rotation threshold
        self.retention_days = 30

    def _get_audit_log_path(self) -> Path:
        """Get the audit log file path."""
        log_dir = getattr(settings, 'LOG_DIR', '/tmp')
        return Path(log_dir) / "guardian_audit.jsonl"

    async def initialize(self) -> None:
        """Initialize the audit logging system."""
        try:
            # Ensure log directory exists
            self.audit_log_path.parent.mkdir(parents=True, exist_ok=True)

            # Write initialization entry
            self.initialization_time = datetime.utcnow()
            init_entry = {
                "timestamp": self.initialization_time.isoformat(),
                "event_type": "guardian_logger_initialization",
                "message": "Guardian Agent audit logging initialized",
                "log_version": "1.0",
                "retention_days": self.retention_days
            }

            await self._write_entry(init_entry)

            # Get current log file size
            if self.audit_log_path.exists():
                self.log_file_size = self.audit_log_path.stat().st_size

            logger.info("guardian_logger_initialized",
                       audit_log_path=str(self.audit_log_path),
                       log_size_bytes=self.log_file_size)

        except Exception as e:
            logger.error("guardian_logger_init_failed",
                        audit_log_path=str(self.audit_log_path),
                        error=str(e))
            raise

    async def log_audit_entry(self, audit_context: Dict[str, Any],
                            validation_result: Dict[str, Any]) -> None:
        """Log comprehensive audit entry for inter-agent message.

        Creates structured audit entry combining message context and
        validation results for security compliance and monitoring.

        :param audit_context: Message context information
        :param validation_result: Security validation results
        """
        try:
            # Create comprehensive audit entry
            audit_entry = {
                "id": f"audit_{self.entries_logged}_{audit_context.get('timestamp')}",
                "timestamp": audit_context.get("timestamp"),
                "subject": audit_context.get("subject"),
                "message_type": self._extract_message_type(audit_context.get("subject", "")),
                "source_agent": validation_result.get("source_agent"),
                "target_agent": validation_result.get("target_agent"),
                "message_size_bytes": audit_context.get("message_size_bytes", 0),
                "security_level": validation_result.get("security_level"),
                "validation_status": validation_result.get("validation_status"),
                "threats_detected": validation_result.get("threats_detected", []),
                "warnings": validation_result.get("warnings", []),
                "sanitized_content": validation_result.get("content_sanitized", {}),
                "metadata": {
                    "sequence": audit_context.get("sequence"),
                    "headers": audit_context.get("headers", {}),
                    "processing_timestamp": datetime.utcnow().isoformat()
                }
            }

            # Write to audit log
            await self._write_entry(audit_entry)

            self.entries_logged += 1

            # Check for log rotation
            await self._check_log_rotation()

            logger.debug(
                "guardian_audit_entry_logged",
                entry_id=audit_entry["id"],
                security_level=audit_entry["security_level"],
                validation_status=audit_entry["validation_status"]
            )

        except Exception as e:
            logger.error("guardian_audit_logging_failed",
                        error=str(e),
                        subject=audit_context.get("subject"))

    async def _write_entry(self, entry: Dict[str, Any]) -> None:
        """Write audit entry to JSONL file.

        :param entry: Audit entry to write
        """
        try:
            # Convert to JSON line format
            json_line = json.dumps(entry, separators=(',', ':'))

            # Append to audit log file
            with open(self.audit_log_path, 'a') as f:
                f.write(json_line + '\n')

            # Update file size tracking
            self.log_file_size += len(json_line) + 1

        except Exception as e:
            logger.error("guardian_audit_write_failed",
                        error=str(e),
                        entry_type=entry.get("event_type", "unknown"))

    async def _check_log_rotation(self) -> None:
        """Check if log rotation is needed based on file size."""
        if self.log_file_size > self.max_log_size:
            await self._rotate_log()

    async def _rotate_log(self) -> None:
        """Rotate the audit log file."""
        try:
            timestamp = datetime.utcnow().strftime("%Y%m%d_%H%M%S")
            rotated_path = self.audit_log_path.with_suffix(f".{timestamp}.jsonl")

            if self.audit_log_path.exists():
                os.rename(self.audit_log_path, rotated_path)

            self.log_file_size = 0

            rotation_entry = {
                "timestamp": datetime.utcnow().isoformat(),
                "event_type": "log_rotation",
                "previous_log": str(rotated_path)
            }

            await self._write_entry(rotation_entry)
            logger.info("guardian_log_rotated", previous_log=str(rotated_path))

        except Exception as e:
            logger.error("guardian_log_rotation_failed", error=str(e))

    def _extract_message_type(self, subject: str) -> str:
        """Extract message type from NATS subject.

        :param subject: NATS subject
        :return: Message type
        """
        parts = subject.split(".")
        return ".".join(parts[-2:]) if len(parts) >= 2 else subject

    async def get_recent_entries(self, limit: int = 100) -> List[Dict[str, Any]]:
        """Retrieve recent audit log entries.

        :param limit: Maximum number of entries to return
        :return: List of recent audit entries
        """
        try:
            if not self.audit_log_path.exists():
                return []

            entries = []
            with open(self.audit_log_path, 'r') as f:
                lines = f.readlines()

            # Get last 'limit' lines
            recent_lines = lines[-limit:] if len(lines) > limit else lines

            for line in recent_lines:
                if line.strip():
                    try:
                        entries.append(json.loads(line.strip()))
                    except json.JSONDecodeError:
                        continue

            logger.debug("guardian_audit_entries_retrieved",
                        entries_count=len(entries),
                        requested_limit=limit)

            return entries

        except Exception as e:
            logger.error("guardian_audit_read_failed",
                        error=str(e),
                        limit=limit)
            return []

    def get_status(self) -> dict:
        """Get logger status information.

        :return: Logger status details
        """
        return {
            "component": "guardian_logger",
            "audit_log_path": str(self.audit_log_path),
            "entries_logged": self.entries_logged,
            "log_file_size_bytes": self.log_file_size,
            "max_log_size_bytes": self.max_log_size,
            "retention_days": self.retention_days,
            "initialization_time": self.initialization_time.isoformat() if self.initialization_time else None,
            "log_exists": self.audit_log_path.exists()
        }