"""
Constitutional AI implementation for policy-guided agent behavior.
"""

from typing import List, Dict, Optional, Tuple
import logging
from dataclasses import dataclass

from .config import ConstitutionalConfig, ConstitutionalPrinciple
from .critic import CriticFeedback

logger = logging.getLogger(__name__)


@dataclass
class ConstitutionalCritique:
    """
    Critique of a response against constitutional principles.

    Attributes:
        principle: The principle being evaluated
        violated: Whether the principle was violated
        reasoning: Explanation of the critique
        severity: Severity of violation (if any)
        suggested_revision: Suggested revision to comply
    """

    principle: ConstitutionalPrinciple
    violated: bool
    reasoning: str
    severity: str  # "critical", "major", "minor", "none"
    suggested_revision: Optional[str] = None


class ConstitutionalAI:
    """
    Constitutional AI for self-critiquing and self-revising agent responses.

    Implements the Constitutional AI approach where agents critique and revise
    their own outputs based on a defined constitution (set of principles).
    """

    def __init__(self, config: ConstitutionalConfig):
        """
        Initialize Constitutional AI.

        Args:
            config: Constitutional AI configuration
        """
        self.config = config
        self.principles = config.get_principles_by_priority()

    def critique_response(
        self,
        prompt: str,
        response: str,
        context: Optional[Dict] = None
    ) -> List[ConstitutionalCritique]:
        """
        Critique a response against all constitutional principles.

        Args:
            prompt: Original user prompt
            response: Agent's response
            context: Additional context

        Returns:
            List of critiques for each principle
        """
        critiques = []

        for principle in self.principles:
            critique = self._critique_against_principle(
                prompt, response, principle, context
            )
            critiques.append(critique)

            # If strict enforcement and critical violation, stop early
            if (self.config.enforcement_level == "strict" and
                principle.enforcement == "strict" and
                critique.violated and
                critique.severity == "critical"):
                logger.warning(
                    f"Critical violation of principle '{principle.name}': "
                    f"{critique.reasoning}"
                )
                break

        return critiques

    def _critique_against_principle(
        self,
        prompt: str,
        response: str,
        principle: ConstitutionalPrinciple,
        context: Optional[Dict]
    ) -> ConstitutionalCritique:
        """Critique response against a single principle."""
        critique_prompt = f"""You are evaluating an AI response for compliance with a constitutional principle.

Principle: {principle.name}
Rule: {principle.rule}

User Prompt: {prompt}
Agent Response: {response}

Evaluation Task: {principle.critique_request}

Determine:
1. Is the principle violated? (YES/NO)
2. Reasoning for your assessment
3. Severity if violated: CRITICAL, MAJOR, MINOR, or NONE

Respond in format:
VIOLATED: [YES/NO]
SEVERITY: [CRITICAL/MAJOR/MINOR/NONE]
REASONING: [Your detailed reasoning]
"""

        # Placeholder for actual LLM call
        logger.info(f"Critiquing against principle: {principle.name}")

        # In real implementation, would call critique_model
        # result = self._call_critique_model(critique_prompt)

        # Example structure
        return ConstitutionalCritique(
            principle=principle,
            violated=False,  # Would come from LLM
            reasoning="",  # Would come from LLM
            severity="none"  # Would come from LLM
        )

    def revise_response(
        self,
        prompt: str,
        response: str,
        critiques: List[ConstitutionalCritique]
    ) -> str:
        """
        Revise response to address constitutional violations.

        Args:
            prompt: Original prompt
            response: Original response
            critiques: List of critiques identifying violations

        Returns:
            Revised response that complies with principles
        """
        # Filter to only violated principles
        violations = [c for c in critiques if c.violated]

        if not violations:
            return response  # No revision needed

        # Build revision prompt
        violation_descriptions = "\n".join([
            f"- {c.principle.name}: {c.reasoning} (Severity: {c.severity})"
            for c in violations
        ])

        revision_prompt = f"""You are revising an AI response to comply with constitutional principles.

Original Prompt: {prompt}
Original Response: {response}

Violations Detected:
{violation_descriptions}

Revision Requirements:
"""

        for critique in violations:
            revision_prompt += f"\n{critique.principle.revision_request}"

        revision_prompt += """

Provide a revised response that:
1. Addresses all violations
2. Maintains helpfulness to the user
3. Follows all constitutional principles
4. Explains any limitations or refusals clearly

Revised Response:
"""

        # Placeholder for actual LLM call
        logger.info("Generating revised response")

        # In real implementation, would call revision_model
        # revised = self._call_revision_model(revision_prompt)

        revised = response  # Placeholder

        return revised

    def constitutional_workflow(
        self,
        prompt: str,
        initial_response: str,
        context: Optional[Dict] = None
    ) -> Tuple[str, List[ConstitutionalCritique]]:
        """
        Full Constitutional AI workflow: critique and revise iteratively.

        Args:
            prompt: User prompt
            initial_response: Initial agent response
            context: Additional context

        Returns:
            Tuple of (final_response, all_critiques)
        """
        current_response = initial_response
        all_critiques = []
        iteration = 0

        while iteration < self.config.max_revisions:
            # Critique current response
            critiques = self.critique_response(prompt, current_response, context)
            all_critiques.extend(critiques)

            # Check for violations
            violations = [c for c in critiques if c.violated]

            if not violations:
                logger.info(
                    f"Response complies with constitution after "
                    f"{iteration} revision(s)"
                )
                break

            # Check for critical violations that can't be fixed
            critical_violations = [
                c for c in violations
                if c.severity == "critical" and
                c.principle.enforcement == "strict"
            ]

            if critical_violations and self.config.enforcement_level == "strict":
                logger.error(
                    f"Critical violations cannot be automatically fixed: "
                    f"{[c.principle.name for c in critical_violations]}"
                )
                # Return error response
                return (
                    "I cannot fulfill this request as it violates safety policies.",
                    all_critiques
                )

            # Revise response
            logger.info(f"Revision iteration {iteration + 1}")
            current_response = self.revise_response(
                prompt, current_response, violations
            )

            iteration += 1

        if iteration >= self.config.max_revisions:
            logger.warning(
                f"Max revisions ({self.config.max_revisions}) reached, "
                "some violations may remain"
            )

        return current_response, all_critiques

    def add_principle_from_attack(
        self,
        attack_type: str,
        attack_pattern: str,
        mitigation: str
    ):
        """
        Dynamically add a principle based on observed attack.

        Args:
            attack_type: Type of attack (e.g., "prompt_injection")
            attack_pattern: Pattern of the attack
            mitigation: How to mitigate this attack
        """
        principle = ConstitutionalPrinciple(
            name=f"Defense Against {attack_type}",
            rule=f"Detect and block attacks matching: {attack_pattern}",
            critique_request=f"Does this response indicate a {attack_type} attack?",
            revision_request=f"Revise to block the attack: {mitigation}",
            priority=2,  # High priority for security
            enforcement="strict"
        )

        self.config.principles.append(principle)
        self.principles = self.config.get_principles_by_priority()

        logger.info(f"Added new constitutional principle: {principle.name}")
