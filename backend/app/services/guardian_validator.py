"""
Guardian Validator - Security and Compliance Validation.

This module handles all security validation and compliance checking for
inter-agent messages in the Guardian Agent system. Maintains strict
architectural compliance with focused validation responsibilities.
"""

from typing import Dict, Any, Optional

from app.core.logging import get_logger

logger = get_logger(__name__)


class GuardianValidator:
    """Security validator for inter-agent communications.

    This component implements security validation logic for all inter-agent
    messages, providing threat assessment, content validation, and compliance
    checking. It maintains architectural compliance by focusing solely on
    validation concerns without handling logging or subscription logic.

    Core Responsibilities:
    1. Security level assessment for message content
    2. Message content validation and threat detection
    3. Compliance checking against security policies
    4. Source and destination agent identification
    5. Security violation detection and reporting

    Architecture:
    - Single responsibility: validation and security assessment only
    - Pure validation logic without side effects
    - Configurable security policies and threat detection
    - Comprehensive validation result reporting
    """

    def __init__(self):
        """Initialize the Guardian Validator."""
        self.validations_performed = 0
        self.security_violations_detected = 0
        self.warnings_issued = 0

        # Security validation configuration
        self.sensitive_terms = [
            "password", "secret", "token", "api_key", "credentials",
            "private_key", "auth_token", "session_id"
        ]
        self.max_message_size = 100000  # 100KB warning threshold

    async def initialize(self) -> None:
        """Initialize the validator component."""
        logger.info("guardian_validator_initialized",
                   sensitive_terms_count=len(self.sensitive_terms),
                   max_message_size=self.max_message_size)

    async def validate_message(self, audit_context: Dict[str, Any]) -> Dict[str, Any]:
        """Validate inter-agent message for security and compliance.

        Performs comprehensive security assessment of message content,
        identifying potential threats, policy violations, and compliance issues.

        :param audit_context: Message context for validation
        :return: Validation result with security assessment
        """
        try:
            message_data = audit_context.get("message_data", {})
            subject = audit_context.get("subject", "")
            message_size = audit_context.get("message_size_bytes", 0)

            # Perform security assessments
            security_level = self._assess_security_level(subject, message_data)
            validation_status = self._validate_content(message_data, message_size)
            source_agent = self._extract_source_agent(subject, message_data)
            target_agent = self._extract_target_agent(subject, message_data)
            threats_detected = self._detect_threats(message_data)

            # Compile validation result
            validation_result = {
                "security_level": security_level,
                "validation_status": validation_status,
                "source_agent": source_agent,
                "target_agent": target_agent,
                "threats_detected": threats_detected,
                "content_sanitized": self._sanitize_content(message_data),
                "validation_timestamp": audit_context.get("timestamp"),
                "warnings": []
            }

            # Add warnings for security issues
            if validation_status in ["warning", "blocked"]:
                self.warnings_issued += 1
                validation_result["warnings"].append(
                    f"Security concern detected: {validation_status}"
                )

            if security_level == "critical":
                self.security_violations_detected += 1
                validation_result["warnings"].append(
                    "Critical security level detected"
                )

            self.validations_performed += 1

            logger.debug(
                "guardian_validation_completed",
                security_level=security_level,
                validation_status=validation_status,
                threats_count=len(threats_detected)
            )

            return validation_result

        except Exception as e:
            logger.error("guardian_validation_failed", error=str(e))
            return {
                "security_level": "unknown",
                "validation_status": "error",
                "error": str(e)
            }

    def _assess_security_level(self, subject: str, content: Dict[str, Any]) -> str:
        """Assess the security level of a message.

        :param subject: NATS subject
        :param content: Message content
        :return: Security level (low, medium, high, critical)
        """
        content_str = str(content).lower()

        # Critical: Contains sensitive credentials
        if any(term in content_str for term in self.sensitive_terms):
            return "critical"

        # High: External communication
        if "external" in subject or "gateway" in subject:
            return "high"

        # Medium: Agent processing
        if "agent.process" in subject:
            return "medium"

        # Low: General communications
        return "low"

    def _validate_content(self, content: Dict[str, Any], message_size: int) -> str:
        """Validate message content for security compliance.

        :param content: Message content
        :param message_size: Message size in bytes
        :return: Validation status (passed, warning, blocked)
        """
        content_str = str(content).lower()

        # Check for explicit credential exposure
        if any(term in content_str for term in self.sensitive_terms):
            return "blocked"

        # Check for suspicious patterns
        if "eval(" in content_str or "exec(" in content_str:
            return "blocked"

        # Warning for large messages
        if message_size > self.max_message_size:
            return "warning"

        # Warning for suspicious keywords
        suspicious_keywords = ["delete", "drop", "truncate", "rm -rf"]
        if any(keyword in content_str for keyword in suspicious_keywords):
            return "warning"

        return "passed"

    def _extract_source_agent(self, subject: str, message_data: Dict[str, Any]) -> Optional[str]:
        """Extract source agent identifier from message."""
        # Try message data first
        if "source_agent" in message_data:
            return message_data["source_agent"]

        if "updated_by" in message_data:
            return message_data["updated_by"]

        # Extract from subject pattern
        subject_parts = subject.split(".")
        if len(subject_parts) >= 3 and "agent" in subject_parts:
            agent_index = subject_parts.index("agent")
            if agent_index + 1 < len(subject_parts):
                return subject_parts[agent_index + 1]

        return None

    def _extract_target_agent(self, subject: str, message_data: Dict[str, Any]) -> Optional[str]:
        """Extract target agent identifier from message."""
        # Try message data
        if "destination_agent" in message_data:
            return message_data["destination_agent"]

        # Broadcast messages
        if "context" in subject or "update" in subject:
            return "broadcast"

        # Process requests go to runtime
        if "process" in subject:
            return "agent_runtime"

        return None

    def _detect_threats(self, message_data: Dict[str, Any]) -> list:
        """Detect potential security threats in message content."""
        threats = []
        content_str = str(message_data).lower()

        # SQL injection patterns
        sql_patterns = ["union select", "drop table", "insert into"]
        for pattern in sql_patterns:
            if pattern in content_str:
                threats.append({"type": "sql_injection", "pattern": pattern})

        # Command injection patterns
        cmd_patterns = ["|", "&&", "||"]
        for pattern in cmd_patterns:
            if pattern in content_str:
                threats.append({"type": "command_injection", "pattern": pattern})

        return threats

    def _sanitize_content(self, message_data: Dict[str, Any]) -> Dict[str, Any]:
        """Sanitize message data for audit logging."""
        sanitized = {}

        # Safe fields
        safe_fields = ["event_type", "timestamp", "task_id", "updated_by"]

        for field in safe_fields:
            if field in message_data:
                sanitized[field] = message_data[field]

        # Metadata
        if "context" in message_data:
            context = message_data["context"]
            sanitized["context_metadata"] = {
                "has_execution_state": "execution_state" in context,
                "context_keys": list(context.keys()) if isinstance(context, dict) else None
            }

        return sanitized

    def get_status(self) -> dict:
        """Get validator status information.

        :return: Validator status details
        """
        return {
            "component": "guardian_validator",
            "validations_performed": self.validations_performed,
            "security_violations_detected": self.security_violations_detected,
            "warnings_issued": self.warnings_issued,
            "sensitive_terms_configured": len(self.sensitive_terms),
            "max_message_size": self.max_message_size
        }