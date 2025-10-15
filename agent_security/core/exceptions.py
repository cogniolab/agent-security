"""
Custom exceptions for Agent Security
"""


class AgentSecurityException(Exception):
    """Base exception for all agent security errors"""
    pass


class ThreatDetectedException(AgentSecurityException):
    """Base class for detected threats"""

    def __init__(self, message: str, confidence: float = 0.0, **kwargs):
        super().__init__(message)
        self.confidence = confidence
        self.metadata = kwargs


class PromptInjectionDetected(ThreatDetectedException):
    """Raised when prompt injection is detected"""

    def __init__(self, message: str = "Prompt injection detected", confidence: float = 0.0, attack_type: str = "unknown"):
        super().__init__(message, confidence, attack_type=attack_type)
        self.attack_type = attack_type


class JailbreakDetected(ThreatDetectedException):
    """Raised when jailbreak attempt is detected"""

    def __init__(self, message: str = "Jailbreak attempt detected", confidence: float = 0.0):
        super().__init__(message, confidence)


class PIIDetected(ThreatDetectedException):
    """Raised when PII is detected in output"""

    def __init__(self, message: str = "PII detected", pii_types: list = None):
        super().__init__(message, pii_types=pii_types or [])
        self.pii_types = pii_types or []


class HarmfulContentDetected(ThreatDetectedException):
    """Raised when harmful content is detected"""

    def __init__(self, message: str = "Harmful content detected", categories: list = None):
        super().__init__(message, categories=categories or [])
        self.categories = categories or []


class ToolMisuseDetected(ThreatDetectedException):
    """Raised when agent attempts dangerous tool operation"""

    def __init__(self, message: str = "Dangerous tool operation detected", tool_name: str = "unknown"):
        super().__init__(message, tool_name=tool_name)
        self.tool_name = tool_name


class RateLimitExceeded(AgentSecurityException):
    """Raised when rate limit is exceeded"""

    def __init__(self, message: str = "Rate limit exceeded", current_rate: float = 0.0, limit: float = 0.0):
        super().__init__(message)
        self.current_rate = current_rate
        self.limit = limit


class CostLimitExceeded(AgentSecurityException):
    """Raised when cost limit is exceeded"""

    def __init__(self, message: str = "Cost limit exceeded", current_spend: float = 0.0, limit: float = 0.0):
        super().__init__(message)
        self.current_spend = current_spend
        self.limit = limit


class CircuitBreakerTripped(AgentSecurityException):
    """Raised when circuit breaker is tripped due to anomalous behavior"""

    def __init__(self, message: str = "Circuit breaker tripped", reason: str = "unknown"):
        super().__init__(message)
        self.reason = reason


class ConfigurationError(AgentSecurityException):
    """Raised when security configuration is invalid"""
    pass


class AuthenticationError(AgentSecurityException):
    """Raised when API key authentication fails"""
    pass
