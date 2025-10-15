"""
PII Redactor

Removes or masks PII from text while preserving context
"""

from typing import Optional
from ..detectors.pii_scanner import PIIScanner


class PIIRedactor:
    """Redacts PII from text"""

    def __init__(self, replacement: str = "[REDACTED]"):
        """
        Initialize redactor

        Args:
            replacement: String to replace PII with
        """
        self.replacement = replacement
        self.scanner = PIIScanner()

    def redact(self, text: str, preserve_type: bool = False) -> str:
        """
        Redact PII from text

        Args:
            text: Text to redact
            preserve_type: If True, shows PII type like [EMAIL_REDACTED]

        Returns:
            Text with PII redacted
        """
        if not text:
            return text

        pii_items = self.scanner.scan(text)

        # Sort by position (descending) to replace from end to start
        pii_items.sort(key=lambda x: x.start_pos, reverse=True)

        redacted_text = text
        for pii in pii_items:
            if preserve_type:
                replacement = f"[{pii.type.value.upper()}_REDACTED]"
            else:
                replacement = self.replacement

            redacted_text = (
                redacted_text[:pii.start_pos] +
                replacement +
                redacted_text[pii.end_pos:]
            )

        return redacted_text
