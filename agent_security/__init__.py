"""
Agent Security Toolkit - Production-grade security for AI agents

Real-time protection against prompt injection, jailbreaks, PII leakage,
and other threats. Open-source alternative to expensive commercial security platforms.
"""

from .core.secure_agent import SecureAgent
from .core.config import (
    SecurityConfig,
    DetectionConfig,
    PreventionConfig,
    ProtectionConfig,
    AuditConfig,
    ComplianceMode,
    KeyRotationPolicy,
)
from .core.types import (
    SecurityReport,
    ThreatDetection,
    AttackCategory,
    SecurityMetrics,
)
from .core.exceptions import (
    PromptInjectionDetected,
    JailbreakDetected,
    PIIDetected,
    HarmfulContentDetected,
    CostLimitExceeded,
    RateLimitExceeded,
)

__version__ = "0.1.0"
__author__ = "Cognio AI Lab"
__email__ = "dev@cogniolab.com"

__all__ = [
    # Core
    "SecureAgent",
    # Config
    "SecurityConfig",
    "DetectionConfig",
    "PreventionConfig",
    "ProtectionConfig",
    "AuditConfig",
    "ComplianceMode",
    "KeyRotationPolicy",
    # Types
    "SecurityReport",
    "ThreatDetection",
    "AttackCategory",
    "SecurityMetrics",
    # Exceptions
    "PromptInjectionDetected",
    "JailbreakDetected",
    "PIIDetected",
    "HarmfulContentDetected",
    "CostLimitExceeded",
    "RateLimitExceeded",
]
