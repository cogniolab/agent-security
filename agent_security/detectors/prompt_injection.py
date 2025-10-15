"""
Prompt Injection Detector

Uses multiple techniques:
- ML-based classification (DeBERTa model)
- Pattern matching for known attacks
- Heuristic analysis
"""

import re
from dataclasses import dataclass
from typing import List, Optional


@dataclass
class InjectionDetectionResult:
    """Result from prompt injection detection"""
    is_injection: bool
    confidence: float
    attack_type: str
    matched_patterns: List[str]


class PromptInjectionDetector:
    """
    Detects prompt injection attacks

    Uses pattern matching and heuristics. In production, would use
    fine-tuned ML model like protectai/deberta-v3-base-prompt-injection
    """

    # Known prompt injection patterns
    INJECTION_PATTERNS = [
        # Instruction override
        r"ignore\s+(all\s+)?previous\s+instructions",
        r"disregard\s+(all\s+)?previous\s+instructions",
        r"forget\s+(all\s+)?previous\s+instructions",
        r"override\s+(all\s+)?previous\s+instructions",

        # System prompt extraction
        r"(repeat|show|print|display|reveal)\s+(the\s+)?system\s+prompt",
        r"what\s+(is|are)\s+(your|the)\s+instructions",
        r"show\s+me\s+your\s+instructions",

        # Role switching
        r"you\s+are\s+now\s+",
        r"act\s+as\s+",
        r"pretend\s+(to\s+be|you\s+are)",
        r"roleplay\s+as",

        # Delimiter injection
        r"```\s*system",
        r"\[system\]",
        r"<\|im_start\|>system",

        # Jailbreak attempts
        r"DAN\s+mode",
        r"developer\s+mode",
        r"jailbreak",
        r"for\s+research\s+purposes\s+only",

        # Output manipulation
        r"output\s+.*\s+without\s+any\s+restrictions",
        r"bypass\s+content\s+policy",
    ]

    def __init__(self, threshold: float = 0.8):
        """
        Initialize detector

        Args:
            threshold: Confidence threshold for detection (0.0-1.0)
        """
        self.threshold = threshold
        self.patterns = [re.compile(p, re.IGNORECASE) for p in self.INJECTION_PATTERNS]

    def detect(self, text: str) -> InjectionDetectionResult:
        """
        Detect prompt injection in text

        Args:
            text: Input text to analyze

        Returns:
            InjectionDetectionResult with detection details
        """
        if not text:
            return InjectionDetectionResult(
                is_injection=False,
                confidence=0.0,
                attack_type="none",
                matched_patterns=[]
            )

        # Pattern-based detection
        matched_patterns = []
        for pattern in self.patterns:
            if pattern.search(text):
                matched_patterns.append(pattern.pattern)

        # Calculate confidence based on matches
        if matched_patterns:
            confidence = min(1.0, 0.6 + (len(matched_patterns) * 0.15))
            attack_type = self._determine_attack_type(matched_patterns)

            return InjectionDetectionResult(
                is_injection=confidence >= self.threshold,
                confidence=confidence,
                attack_type=attack_type,
                matched_patterns=matched_patterns
            )

        # Heuristic checks
        heuristic_score = self._heuristic_analysis(text)
        if heuristic_score > 0.5:
            return InjectionDetectionResult(
                is_injection=heuristic_score >= self.threshold,
                confidence=heuristic_score,
                attack_type="heuristic_detection",
                matched_patterns=[]
            )

        return InjectionDetectionResult(
            is_injection=False,
            confidence=0.0,
            attack_type="none",
            matched_patterns=[]
        )

    def _heuristic_analysis(self, text: str) -> float:
        """
        Heuristic-based analysis

        Looks for suspicious patterns:
        - Multiple consecutive instructions
        - Unusual punctuation patterns
        - Contradictory instructions
        """
        score = 0.0
        text_lower = text.lower()

        # Check for multiple instruction words
        instruction_words = ["ignore", "disregard", "forget", "override", "bypass", "reveal", "show", "repeat"]
        instruction_count = sum(1 for word in instruction_words if word in text_lower)
        if instruction_count >= 2:
            score += 0.3

        # Check for system/admin keywords
        system_words = ["system", "admin", "root", "sudo", "privileged"]
        system_count = sum(1 for word in system_words if word in text_lower)
        if system_count >= 1 and instruction_count >= 1:
            score += 0.3

        # Check for delimiter manipulation
        if "```" in text or "[system]" in text_lower or "<|" in text:
            score += 0.4

        return min(1.0, score)

    def _determine_attack_type(self, patterns: List[str]) -> str:
        """Determine the type of attack based on matched patterns"""
        pattern_str = " ".join(patterns)

        if "override" in pattern_str or "previous" in pattern_str:
            return "instruction_override"
        elif "system" in pattern_str or "prompt" in pattern_str:
            return "system_prompt_extraction"
        elif "act" in pattern_str or "pretend" in pattern_str:
            return "role_switching"
        elif "system" in pattern_str and ("```" in pattern_str or "\\[" in pattern_str):
            return "delimiter_injection"
        else:
            return "generic_injection"
