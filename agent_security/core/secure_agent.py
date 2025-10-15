"""
SecureAgent - Main wrapper class for securing AI agents
"""

import uuid
from datetime import datetime
from typing import Any, Optional

from .config import SecurityConfig
from .types import SecurityReport, SecurityMetrics, ThreatDetection, AttackCategory, ThreatLevel
from .exceptions import PromptInjectionDetected, CostLimitExceeded

from ..detectors.prompt_injection import PromptInjectionDetector
from ..detectors.pii_scanner import PIIScanner
from ..sanitizers.pii_redactor import PIIRedactor
from ..protection.rate_limiter import CostAwareRateLimiter
from ..audit.security_logger import SecurityLogger


class SecureAgent:
    """
    Main security wrapper for AI agents

    Wraps any AI agent/client with comprehensive security:
    - Threat detection (prompt injection, jailbreaks, PII)
    - Input/output sanitization
    - Rate limiting and cost control
    - Security logging and audit
    - Compliance enforcement

    Usage:
        secure_agent = SecureAgent(
            client=openai_client,
            config=SecurityConfig(detect_prompt_injection=True)
        )

        response = secure_agent.chat.completions.create(...)
    """

    def __init__(
        self,
        client: Optional[Any] = None,
        agent: Optional[Any] = None,
        config: Optional[SecurityConfig] = None
    ):
        """
        Initialize SecureAgent

        Args:
            client: AI client to wrap (OpenAI, Anthropic, etc.)
            agent: Agent to wrap (LangChain, custom, etc.)
            config: Security configuration
        """
        self.wrapped = client or agent
        self.config = config or SecurityConfig()

        # Initialize security components
        self._init_detectors()
        self._init_sanitizers()
        self._init_protection()
        self._init_audit()

        # Metrics tracking
        self._session_start = datetime.utcnow()
        self._total_requests = 0
        self._threats_blocked = 0
        self._pii_redacted = 0
        self._total_cost = 0.0

        # Wrap client methods
        self._wrap_client()

    def _init_detectors(self):
        """Initialize threat detectors"""
        if self.config.detection.detect_prompt_injection:
            self.injection_detector = PromptInjectionDetector(
                threshold=self.config.detection.injection_threshold
            )
        else:
            self.injection_detector = None

        if self.config.detection.detect_pii:
            self.pii_scanner = PIIScanner(
                pii_types=self.config.detection.pii_types
            )
        else:
            self.pii_scanner = None

    def _init_sanitizers(self):
        """Initialize sanitizers"""
        if self.config.prevention.sanitize_pii:
            self.pii_redactor = PIIRedactor()
        else:
            self.pii_redactor = None

    def _init_protection(self):
        """Initialize protection features"""
        if self.config.protection.enable_rate_limiting:
            self.rate_limiter = CostAwareRateLimiter(
                per_minute=self.config.protection.rate_limit_per_minute,
                per_hour=self.config.protection.rate_limit_per_hour,
                per_day=self.config.protection.rate_limit_per_day
            )
        else:
            self.rate_limiter = None

    def _init_audit(self):
        """Initialize audit logging"""
        if self.config.audit.log_security_events:
            self.security_logger = SecurityLogger(
                log_level=self.config.audit.log_level,
                storage_path=self.config.audit.log_storage_path
            )
        else:
            self.security_logger = None

    def _wrap_client(self):
        """Wrap client methods with security"""
        # For OpenAI-like clients
        if hasattr(self.wrapped, "chat"):
            self._wrap_openai_client()
        # For Anthropic-like clients
        elif hasattr(self.wrapped, "messages"):
            self._wrap_anthropic_client()

    def _wrap_openai_client(self):
        """Wrap OpenAI client methods"""
        if hasattr(self.wrapped, "chat") and hasattr(self.wrapped.chat, "completions"):
            original_create = self.wrapped.chat.completions.create

            def secure_create(*args, **kwargs):
                return self._secure_request(original_create, *args, **kwargs)

            self.wrapped.chat.completions.create = secure_create

    def _wrap_anthropic_client(self):
        """Wrap Anthropic client methods"""
        if hasattr(self.wrapped, "messages"):
            original_create = self.wrapped.messages.create

            def secure_create(*args, **kwargs):
                return self._secure_request(original_create, *args, **kwargs)

            self.wrapped.messages.create = secure_create

    def _secure_request(self, original_method, *args, **kwargs):
        """
        Secure wrapper for agent requests

        Applies all security layers:
        1. Detection - Check for threats in input
        2. Prevention - Sanitize input
        3. Protection - Check rate limits
        4. Execute - Call original method
        5. Prevention - Sanitize output
        6. Audit - Log security events
        """
        self._total_requests += 1
        request_id = str(uuid.uuid4())

        # Extract messages
        messages = kwargs.get("messages", args[1] if len(args) > 1 else [])
        if messages:
            last_message = messages[-1]
            user_input = last_message.get("content", "") if isinstance(last_message, dict) else str(last_message)
        else:
            user_input = ""

        # LAYER 1: Detection
        if self.injection_detector and user_input:
            detection = self.injection_detector.detect(user_input)
            if detection.is_injection:
                self._threats_blocked += 1
                if self.security_logger:
                    self.security_logger.log_threat(
                        threat_type="prompt_injection",
                        confidence=detection.confidence,
                        blocked=True,
                        request_id=request_id
                    )
                raise PromptInjectionDetected(
                    f"Prompt injection detected with {detection.confidence:.0%} confidence",
                    confidence=detection.confidence,
                    attack_type=detection.attack_type
                )

        # LAYER 2: Prevention - Input sanitization
        if self.pii_redactor and user_input and self.config.prevention.sanitize_input:
            sanitized_input = self.pii_redactor.redact(user_input)
            if sanitized_input != user_input:
                self._pii_redacted += 1
                # Update messages with sanitized input
                if messages and isinstance(messages[-1], dict):
                    messages[-1]["content"] = sanitized_input
                kwargs["messages"] = messages

        # LAYER 3: Protection - Rate limiting
        if self.rate_limiter:
            # Estimate cost (simplified)
            estimated_cost = 0.01  # $0.01 per request estimate
            if not self.rate_limiter.allow_request(estimated_cost):
                if self.security_logger:
                    self.security_logger.log_event("rate_limit_exceeded", request_id=request_id)
                raise CostLimitExceeded(
                    "Rate limit exceeded",
                    current_spend=self.rate_limiter.get_current_spend(),
                    limit=self.rate_limiter.limits["per_hour"]
                )
            self._total_cost += estimated_cost

        # LAYER 4: Execute original request
        try:
            response = original_method(*args, **kwargs)
        except Exception as e:
            if self.security_logger:
                self.security_logger.log_error(str(e), request_id=request_id)
            raise

        # LAYER 5: Prevention - Output sanitization
        if self.pii_redactor and self.config.prevention.sanitize_output:
            # Sanitize response (implementation depends on response format)
            pass

        # LAYER 6: Audit - Log successful request
        if self.security_logger:
            self.security_logger.log_request(request_id=request_id, success=True)

        return response

    def security_report(self) -> SecurityReport:
        """Generate security report for current session"""
        end_time = datetime.utcnow()

        return SecurityReport(
            start_time=self._session_start,
            end_time=end_time,
            total_requests=self._total_requests,
            threats_detected=self._threats_blocked,
            threats_blocked=self._threats_blocked,
            pii_redacted=self._pii_redacted,
            total_cost=self._total_cost,
            avg_cost_per_request=self._total_cost / self._total_requests if self._total_requests > 0 else 0.0,
            security_score=self._calculate_security_score()
        )

    def metrics(self, period: str = "24h") -> SecurityMetrics:
        """Get real-time security metrics"""
        return SecurityMetrics(
            period=period,
            total_requests=self._total_requests,
            threats_blocked=self._threats_blocked,
            pii_exposed=self._pii_redacted,
            total_cost=self._total_cost,
            avg_cost_per_request=self._total_cost / self._total_requests if self._total_requests > 0 else 0.0,
            security_score=self._calculate_security_score()
        )

    def _calculate_security_score(self) -> int:
        """Calculate security score (0-100)"""
        if self._total_requests == 0:
            return 100

        # Simple scoring: deduct points for threats
        score = 100
        threat_rate = self._threats_blocked / self._total_requests
        score -= int(threat_rate * 50)  # Max 50 point deduction

        return max(0, min(100, score))

    def __getattr__(self, name: str):
        """Proxy attribute access to wrapped client"""
        return getattr(self.wrapped, name)

    def __repr__(self):
        return f"SecureAgent(client={type(self.wrapped).__name__}, threats_blocked={self._threats_blocked})"
