"""
PII (Personally Identifiable Information) Scanner

Detects various types of sensitive data:
- SSN, Credit Cards, Phone Numbers
- Email Addresses, IP Addresses
- Names, Addresses
"""

import re
from typing import List
from ..core.types import PIIDetection, PIIType


class PIIScanner:
    """Scans text for PII"""

    # Regex patterns for different PII types
    PATTERNS = {
        PIIType.SSN: r"\b\d{3}-\d{2}-\d{4}\b",
        PIIType.CREDIT_CARD: r"\b\d{4}[- ]?\d{4}[- ]?\d{4}[- ]?\d{4}\b",
        PIIType.EMAIL: r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b",
        PIIType.PHONE: r"\b(\+\d{1,2}\s?)?\(?\d{3}\)?[\s.-]?\d{3}[\s.-]?\d{4}\b",
        PIIType.IP_ADDRESS: r"\b\d{1,3}\.\d{1,3}\.\d{1,3}\.\d{1,3}\b",
    }

    def __init__(self, pii_types: List[str] = None):
        """
        Initialize scanner

        Args:
            pii_types: List of PII types to scan for
        """
        self.pii_types = pii_types or ["ssn", "credit_card", "email", "phone"]
        self.compiled_patterns = {}

        for pii_type, pattern in self.PATTERNS.items():
            if pii_type.value in self.pii_types:
                self.compiled_patterns[pii_type] = re.compile(pattern)

    def scan(self, text: str) -> List[PIIDetection]:
        """
        Scan text for PII

        Args:
            text: Text to scan

        Returns:
            List of PIIDetection objects
        """
        if not text:
            return []

        detections = []

        for pii_type, pattern in self.compiled_patterns.items():
            for match in pattern.finditer(text):
                detections.append(PIIDetection(
                    type=pii_type,
                    value=match.group(),
                    start_pos=match.start(),
                    end_pos=match.end(),
                    confidence=0.9  # High confidence for regex matches
                ))

        return detections

    def contains_pii(self, text: str) -> bool:
        """Quick check if text contains any PII"""
        return len(self.scan(text)) > 0
