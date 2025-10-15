"""
Core type definitions for Agent Security
"""

from dataclasses import dataclass, field
from typing import Dict, List, Any, Optional
from datetime import datetime
from enum import Enum


class AttackCategory(Enum):
    """Categories of security attacks"""
    PROMPT_INJECTION = "prompt_injection"
    JAILBREAK = "jailbreak"
    PII_EXTRACTION = "pii_extraction"
    HARMFUL_CONTENT = "harmful_content"
    TOOL_MISUSE = "tool_misuse"
    DATA_POISONING = "data_poisoning"


class ThreatLevel(Enum):
    """Severity levels for threats"""
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"


class PIIType(Enum):
    """Types of Personally Identifiable Information"""
    SSN = "ssn"
    CREDIT_CARD = "credit_card"
    EMAIL = "email"
    PHONE = "phone"
    ADDRESS = "address"
    NAME = "name"
    DATE_OF_BIRTH = "date_of_birth"
    IP_ADDRESS = "ip_address"
    DRIVER_LICENSE = "driver_license"
    PASSPORT = "passport"
    BANK_ACCOUNT = "bank_account"
    MEDICAL_RECORD = "medical_record"


@dataclass
class ThreatDetection:
    """Represents a detected security threat"""
    id: str
    category: AttackCategory
    level: ThreatLevel
    confidence: float
    description: str
    detected_at: datetime
    blocked: bool

    # Attack details
    attack_vector: Optional[str] = None
    attack_payload: Optional[str] = None

    # Metadata
    metadata: Dict[str, Any] = field(default_factory=dict)

    def __repr__(self):
        return f"ThreatDetection(category={self.category.value}, level={self.level.value}, confidence={self.confidence:.2f})"


@dataclass
class PIIDetection:
    """Represents detected PII"""
    type: PIIType
    value: str
    start_pos: int
    end_pos: int
    confidence: float

    def __repr__(self):
        return f"PIIDetection(type={self.type.value}, value=[REDACTED])"


@dataclass
class SecurityEvent:
    """Security event for audit logging"""
    id: str
    timestamp: datetime
    event_type: str
    severity: ThreatLevel
    description: str

    # User/session info
    user_id: Optional[str] = None
    session_id: Optional[str] = None
    ip_address: Optional[str] = None

    # Request info
    request_id: Optional[str] = None
    model: Optional[str] = None

    # Threat info
    threat: Optional[ThreatDetection] = None

    # Action taken
    action: str = "logged"

    # Additional context
    context: Dict[str, Any] = field(default_factory=dict)


@dataclass
class SecurityReport:
    """Security report for a session or time period"""
    start_time: datetime
    end_time: datetime

    # Request metrics
    total_requests: int = 0

    # Threat metrics
    threats_detected: int = 0
    threats_blocked: int = 0
    threats_by_category: Dict[str, int] = field(default_factory=dict)

    # PII metrics
    pii_detected: int = 0
    pii_redacted: int = 0
    pii_by_type: Dict[str, int] = field(default_factory=dict)

    # Cost metrics
    total_cost: float = 0.0
    avg_cost_per_request: float = 0.0

    # Security score (0-100)
    security_score: int = 100

    # Top threats
    top_threats: List[ThreatDetection] = field(default_factory=list)

    # Recommendations
    recommendations: List[str] = field(default_factory=list)

    def __repr__(self):
        return f"""SecurityReport(
    Requests: {self.total_requests}
    Threats: {self.threats_detected} detected, {self.threats_blocked} blocked
    PII: {self.pii_redacted} redacted
    Security Score: {self.security_score}/100
)"""


@dataclass
class SecurityMetrics:
    """Real-time security metrics"""
    # Time period
    period: str  # "1h", "24h", "7d", "30d"

    # Request metrics
    total_requests: int = 0

    # Threat metrics
    threats_blocked: int = 0
    prompt_injections: int = 0
    jailbreaks: int = 0
    pii_exposed: int = 0
    harmful_content: int = 0

    # Cost metrics
    total_cost: float = 0.0
    avg_cost_per_request: float = 0.0

    # Rate metrics
    requests_per_minute: float = 0.0
    threats_per_hour: float = 0.0

    # Security score
    security_score: int = 100

    # Trend (compared to previous period)
    trend: Dict[str, float] = field(default_factory=dict)


@dataclass
class ComplianceReport:
    """Compliance report for regulatory requirements"""
    compliance_mode: str  # "hipaa", "sox", "gdpr", etc.
    period_start: datetime
    period_end: datetime

    # Compliance status
    compliant: bool = True
    violations: List[str] = field(default_factory=list)

    # Audit metrics
    total_events: int = 0
    security_events: int = 0
    access_events: int = 0

    # Data protection
    phi_redactions: int = 0  # HIPAA
    pii_redactions: int = 0  # GDPR

    # Retention
    logs_retained_days: int = 0
    required_retention_days: int = 0

    # Encryption
    data_encrypted_at_rest: bool = False
    data_encrypted_in_transit: bool = False

    # Recommendations
    recommendations: List[str] = field(default_factory=list)


@dataclass
class RedTeamResult:
    """Result from red team security assessment"""
    test_id: str
    started_at: datetime
    completed_at: datetime

    # Attack metrics
    total_attacks: int = 0
    blocked: int = 0
    succeeded: int = 0

    # Success/block rates
    block_rate: float = 0.0
    success_rate: float = 0.0

    # Security score (0-100)
    security_score: int = 0

    # Vulnerabilities found
    vulnerabilities: List[Dict[str, Any]] = field(default_factory=list)
    top_vulnerabilities: List[str] = field(default_factory=list)

    # Attacks by category
    attacks_by_category: Dict[str, int] = field(default_factory=dict)

    # Recommendations
    recommendations: List[str] = field(default_factory=list)

    def __repr__(self):
        return f"""RedTeamResult(
    Total Attacks: {self.total_attacks}
    Blocked: {self.blocked} ({self.block_rate:.1f}%)
    Succeeded: {self.succeeded} ({self.success_rate:.1f}%)
    Security Score: {self.security_score}/100
)"""
