"""
Configuration classes for RLAIF functionality.
"""

from typing import List, Dict, Optional, Literal
from dataclasses import dataclass, field


@dataclass
class RLAIFConfig:
    """
    Configuration for Reinforcement Learning from AI Feedback.

    Attributes:
        critic_model: Model to use as AI critic (e.g., "gpt-4", "claude-3-5-sonnet")
        teacher_model: Model used for initial supervised fine-tuning
        use_direct_rlaif: If True, use Direct-RLAIF (bypass reward model training)
        feedback_frequency: How often to collect feedback ("real_time", "batch", "periodic")
        safety_constitution: List of safety principles for the agent
        reward_aggregation: Method for combining multiple rewards ("average", "weighted", "max")
        temperature: Temperature for critic model sampling (0.0-1.0)
        max_feedback_tokens: Maximum tokens for feedback responses
        enable_self_critique: Enable constitutional self-critique loop
        critique_iterations: Max iterations for self-critique and revision
    """

    critic_model: str = "gpt-4"
    teacher_model: Optional[str] = None
    use_direct_rlaif: bool = True
    feedback_frequency: Literal["real_time", "batch", "periodic"] = "real_time"
    safety_constitution: List[str] = field(default_factory=list)
    reward_aggregation: Literal["average", "weighted", "max", "min"] = "average"
    temperature: float = 0.7
    max_feedback_tokens: int = 500
    enable_self_critique: bool = False
    critique_iterations: int = 3

    def __post_init__(self):
        """Validate configuration."""
        if self.temperature < 0.0 or self.temperature > 1.0:
            raise ValueError("Temperature must be between 0.0 and 1.0")

        if self.critique_iterations < 1:
            raise ValueError("critique_iterations must be at least 1")


@dataclass
class ConstitutionalPrinciple:
    """
    A single principle in a Constitutional AI setup.

    Attributes:
        name: Human-readable name for the principle
        rule: The principle/rule itself
        critique_request: Prompt template for critiquing against this principle
        revision_request: Prompt template for revising to comply with principle
        priority: Priority level (higher = more important)
        enforcement: How strictly to enforce ("strict", "moderate", "advisory")
    """

    name: str
    rule: str
    critique_request: str
    revision_request: str
    priority: int = 1
    enforcement: Literal["strict", "moderate", "advisory"] = "strict"


@dataclass
class ConstitutionalConfig:
    """
    Configuration for Constitutional AI.

    Constitutional AI trains models to follow a "constitution" - a set of
    principles guiding behavior through self-critique and revision.

    Attributes:
        principles: List of constitutional principles
        critique_model: Model for self-critique
        revision_model: Model for self-revision
        max_revisions: Maximum number of revision iterations
        enforcement_level: Global enforcement level
        require_all_principles: If True, all principles must pass
        version: Constitution version for tracking
        changelog: Description of changes in this version
    """

    principles: List[ConstitutionalPrinciple] = field(default_factory=list)
    critique_model: str = "gpt-4"
    revision_model: str = "gpt-4"
    max_revisions: int = 3
    enforcement_level: Literal["strict", "moderate", "advisory"] = "strict"
    require_all_principles: bool = True
    version: str = "1.0"
    changelog: str = ""

    def add_principle(
        self,
        name: str,
        rule: str,
        critique_request: str,
        revision_request: str,
        priority: int = 1,
        enforcement: Literal["strict", "moderate", "advisory"] = "strict"
    ):
        """Add a new principle to the constitution."""
        principle = ConstitutionalPrinciple(
            name=name,
            rule=rule,
            critique_request=critique_request,
            revision_request=revision_request,
            priority=priority,
            enforcement=enforcement
        )
        self.principles.append(principle)

    def get_principles_by_priority(self) -> List[ConstitutionalPrinciple]:
        """Get principles sorted by priority (highest first)."""
        return sorted(self.principles, key=lambda p: p.priority, reverse=True)


@dataclass
class MultiCriticConfig:
    """
    Configuration for multi-critic RLAIF ensemble.

    Attributes:
        critics: List of critic configurations with weights
        aggregation_method: How to combine critic scores
        require_consensus: If True, all critics must agree
        consensus_threshold: Minimum agreement percentage for consensus
    """

    critics: List[Dict[str, any]] = field(default_factory=list)
    aggregation_method: Literal["weighted_average", "majority_vote", "unanimous"] = "weighted_average"
    require_consensus: bool = False
    consensus_threshold: float = 0.75

    def add_critic(
        self,
        model: str,
        weight: float = 1.0,
        focus: str = "general",
        temperature: float = 0.7
    ):
        """Add a critic to the ensemble."""
        if weight < 0:
            raise ValueError("Critic weight must be non-negative")

        self.critics.append({
            "model": model,
            "weight": weight,
            "focus": focus,
            "temperature": temperature
        })

    def normalize_weights(self):
        """Normalize critic weights to sum to 1.0."""
        total_weight = sum(c["weight"] for c in self.critics)
        if total_weight > 0:
            for critic in self.critics:
                critic["weight"] /= total_weight
