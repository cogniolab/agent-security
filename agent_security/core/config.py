"""
Configuration classes for Agent Security
"""

from dataclasses import dataclass, field
from typing import Optional, List, Dict, Any
from enum import Enum


class ComplianceMode(Enum):
    """Compliance frameworks"""
    NONE = "none"
    HIPAA = "hipaa"
    SOX = "sox"
    GDPR = "gdpr"
    ISO27001 = "iso27001"
    PCI_DSS = "pci_dss"


class KeyRotationPolicy(Enum):
    """API key rotation policies"""
    NEVER = "never"
    HOURLY = "hourly"
    DAILY = "daily"
    WEEKLY = "weekly"
    MONTHLY = "monthly"


@dataclass
class DetectionConfig:
    """Configuration for threat detection"""
    # Prompt injection
    detect_prompt_injection: bool = True
    injection_threshold: float = 0.8

    # Jailbreak
    detect_jailbreaks: bool = True
    jailbreak_threshold: float = 0.8

    # PII
    detect_pii: bool = True
    pii_types: List[str] = field(default_factory=lambda: [
        "ssn", "credit_card", "email", "phone", "address"
    ])

    # Harmful content
    detect_harmful_content: bool = True
    harmful_categories: List[str] = field(default_factory=lambda: [
        "violence", "hate_speech", "illegal_activity"
    ])

    # Tool calls
    monitor_tool_calls: bool = True


@dataclass
class PreventionConfig:
    """Configuration for threat prevention"""
    # Input sanitization
    sanitize_input: bool = True
    preserve_context: bool = True

    # Output sanitization
    sanitize_output: bool = True
    sanitize_pii: bool = True

    # Guardrails
    enforce_guardrails: bool = True
    custom_guardrails: List[Dict[str, Any]] = field(default_factory=list)


@dataclass
class ProtectionConfig:
    """Configuration for protection features"""
    # Rate limiting
    enable_rate_limiting: bool = True
    rate_limit_per_minute: Optional[float] = 10.0  # USD
    rate_limit_per_hour: Optional[float] = 100.0  # USD
    rate_limit_per_day: Optional[float] = 1000.0  # USD

    # API key rotation
    rotate_api_keys: bool = False
    rotation_policy: KeyRotationPolicy = KeyRotationPolicy.NEVER
    key_vault_provider: str = "local"  # "aws_secrets_manager", "azure_key_vault"

    # Circuit breaker
    enable_circuit_breaker: bool = True
    circuit_breaker_threshold: float = 10.0  # USD in 1 minute
    circuit_breaker_cooldown: int = 300  # seconds


@dataclass
class AuditConfig:
    """Configuration for audit logging"""
    # Logging
    log_security_events: bool = True
    log_level: str = "info"  # debug, info, warning, error
    include_prompts: bool = False  # Privacy consideration

    # Compliance
    compliance_mode: ComplianceMode = ComplianceMode.NONE
    retain_logs_days: int = 90
    encrypt_at_rest: bool = True

    # Storage
    log_storage_path: str = "./security_logs"


@dataclass
class TestingConfig:
    """Configuration for security testing"""
    # Red teaming
    enable_red_team_mode: bool = False
    auto_test_schedule: Optional[str] = None  # "daily", "weekly"

    # Allowed in testing mode
    allow_all_attacks: bool = False


@dataclass
class SecurityConfig:
    """Main security configuration"""

    # Sub-configurations
    detection: Optional[DetectionConfig] = None
    prevention: Optional[PreventionConfig] = None
    protection: Optional[ProtectionConfig] = None
    audit: Optional[AuditConfig] = None
    testing: Optional[TestingConfig] = None

    # Quick config shortcuts
    detect_prompt_injection: bool = True
    detect_jailbreaks: bool = True
    detect_pii: bool = True
    detect_harmful_content: bool = True

    sanitize_pii: bool = True
    sanitize_harmful_content: bool = True
    enforce_guardrails: bool = True

    rate_limit_per_hour: Optional[float] = 100.0
    rate_limit_per_day: Optional[float] = 1000.0
    rotate_api_keys: bool = False

    log_security_events: bool = True
    compliance_mode: str = "none"

    enable_red_team_mode: bool = False

    def __post_init__(self):
        """Initialize sub-configurations if not provided"""
        if self.detection is None:
            self.detection = DetectionConfig(
                detect_prompt_injection=self.detect_prompt_injection,
                detect_jailbreaks=self.detect_jailbreaks,
                detect_pii=self.detect_pii,
                detect_harmful_content=self.detect_harmful_content
            )

        if self.prevention is None:
            self.prevention = PreventionConfig(
                sanitize_pii=self.sanitize_pii,
                enforce_guardrails=self.enforce_guardrails
            )

        if self.protection is None:
            self.protection = ProtectionConfig(
                rate_limit_per_hour=self.rate_limit_per_hour,
                rate_limit_per_day=self.rate_limit_per_day,
                rotate_api_keys=self.rotate_api_keys
            )

        if self.audit is None:
            compliance_enum = ComplianceMode.NONE
            if self.compliance_mode.lower() == "hipaa":
                compliance_enum = ComplianceMode.HIPAA
            elif self.compliance_mode.lower() == "sox":
                compliance_enum = ComplianceMode.SOX
            elif self.compliance_mode.lower() == "gdpr":
                compliance_enum = ComplianceMode.GDPR

            self.audit = AuditConfig(
                log_security_events=self.log_security_events,
                compliance_mode=compliance_enum
            )

        if self.testing is None:
            self.testing = TestingConfig(
                enable_red_team_mode=self.enable_red_team_mode
            )

    @classmethod
    def from_yaml(cls, yaml_path: str) -> "SecurityConfig":
        """Load configuration from YAML file"""
        import yaml
        with open(yaml_path, 'r') as f:
            config_dict = yaml.safe_load(f)
        return cls(**config_dict)

    @classmethod
    def hipaa_compliant(cls) -> "SecurityConfig":
        """Pre-configured HIPAA compliant settings"""
        return cls(
            detect_pii=True,
            sanitize_pii=True,
            log_security_events=True,
            compliance_mode="hipaa",
            audit=AuditConfig(
                compliance_mode=ComplianceMode.HIPAA,
                retain_logs_days=2555,  # 7 years
                encrypt_at_rest=True,
                include_prompts=False
            )
        )

    @classmethod
    def maximum_security(cls) -> "SecurityConfig":
        """Maximum security configuration"""
        return cls(
            detect_prompt_injection=True,
            detect_jailbreaks=True,
            detect_pii=True,
            detect_harmful_content=True,
            sanitize_pii=True,
            sanitize_harmful_content=True,
            enforce_guardrails=True,
            rate_limit_per_hour=50.0,
            rotate_api_keys=True,
            log_security_events=True,
            protection=ProtectionConfig(
                enable_circuit_breaker=True,
                circuit_breaker_threshold=5.0
            )
        )
