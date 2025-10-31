"""
Agent Security Toolkit - Production-grade security for AI agents

Real-time protection against prompt injection, jailbreaks, PII leakage,
and other threats. Open-source alternative to expensive commercial security platforms.

New in v0.2.0:
- RLAIF (Reinforcement Learning from AI Feedback)
- Direct-RLAIF (d-RLAIF) for efficient alignment
- Constitutional AI for policy-guided behavior
- Multi-critic ensemble methods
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

# RLAIF imports
from .rlaif import (
    RLAIFConfig,
    ConstitutionalConfig,
    AICritic,
    MultiCritic,
    ConstitutionalAI,
)

__version__ = "0.2.0"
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
    # RLAIF
    "RLAIFConfig",
    "ConstitutionalConfig",
    "AICritic",
    "MultiCritic",
    "ConstitutionalAI",
]
