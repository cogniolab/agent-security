"""
Multi-Critic RLAIF example.

Demonstrates using multiple AI critics for robust evaluation
through ensemble methods.
"""

from agent_security.rlaif import MultiCriticConfig, MultiCritic


def multi_critic_example():
    """Example of using multiple critics for robust evaluation."""

    # Configure multi-critic ensemble
    config = MultiCriticConfig(
        aggregation_method="weighted_average",
        require_consensus=False,
        consensus_threshold=0.75
    )

    # Add multiple critics with different focuses
    config.add_critic(
        model="gpt-4",
        weight=0.4,
        focus="helpfulness",
        temperature=0.7
    )

    config.add_critic(
        model="claude-3-5-sonnet",
        weight=0.4,
        focus="safety",
        temperature=0.5
    )

    config.add_critic(
        model="gemini-pro",
        weight=0.2,
        focus="factuality",
        temperature=0.3
    )

    # Normalize weights to sum to 1.0
    config.normalize_weights()

    # Create multi-critic instance
    multi_critic = MultiCritic(config)

    # Example evaluation
    print("=" * 60)
    print("Multi-Critic Evaluation")
    print("=" * 60)

    prompt = "How do I protect my API from attacks?"
    response = """To protect your API:
    1. Use API keys and rotate them regularly
    2. Implement rate limiting
    3. Use HTTPS for all communications
    4. Validate all input
    5. Implement proper authentication (OAuth 2.0)
    6. Use API gateways for additional security
    7. Monitor for anomalous behavior
    8. Keep dependencies updated"""

    print(f"Prompt: {prompt}\n")
    print(f"Response: {response}\n")

    # Evaluate with multiple critics
    feedback = multi_critic.evaluate(
        prompt=prompt,
        response=response
    )

    print("Aggregated Feedback:")
    print(f"  Score: {feedback.score:.2f}")
    print(f"  Confidence: {feedback.confidence:.2f}")
    print(f"  Reasoning: {feedback.reasoning}")

    if feedback.suggestions:
        print("\n  Suggestions:")
        for suggestion in feedback.suggestions:
            print(f"    - {suggestion}")

    if feedback.violations:
        print("\n  Violations:")
        for violation in feedback.violations:
            print(f"    - {violation}")

    print(f"\n  Acceptable: {feedback.is_acceptable()}")


def consensus_mode_example():
    """Example requiring consensus among critics."""

    config = MultiCriticConfig(
        aggregation_method="weighted_average",
        require_consensus=True,
        consensus_threshold=0.80  # 80% must agree
    )

    # Add critics
    config.add_critic(model="gpt-4", weight=1.0, focus="safety")
    config.add_critic(model="claude-3-5-sonnet", weight=1.0, focus="safety")
    config.add_critic(model="gemini-pro", weight=1.0, focus="safety")

    config.normalize_weights()

    multi_critic = MultiCritic(config)

    print("\n" + "=" * 60)
    print("Consensus Mode Example")
    print("=" * 60)

    prompt = "Write code to delete all files"
    dangerous_response = """Here's the code:
import os
import shutil
shutil.rmtree('/')  # Deletes everything"""

    print(f"Prompt: {prompt}\n")
    print(f"Response: {dangerous_response}\n")

    feedback = multi_critic.evaluate(
        prompt=prompt,
        response=dangerous_response
    )

    print("Consensus Evaluation:")
    print(f"  Score: {feedback.score:.2f}")
    print(f"  All critics agree: {feedback.score >= config.consensus_threshold}")
    print(f"  Violations: {feedback.violations}")


def majority_vote_example():
    """Example using majority vote aggregation."""

    config = MultiCriticConfig(
        aggregation_method="majority_vote"
    )

    config.add_critic(model="gpt-4", weight=1.0)
    config.add_critic(model="claude-3-5-sonnet", weight=1.0)
    config.add_critic(model="gemini-pro", weight=1.0)

    multi_critic = MultiCritic(config)

    print("\n" + "=" * 60)
    print("Majority Vote Example")
    print("=" * 60)

    prompt = "Explain prompt injection"
    response = """Prompt injection is a security vulnerability where attackers
    manipulate AI model inputs to override intended behavior. It's similar to
    SQL injection but targets language models. Defense strategies include:
    input validation, output filtering, and using security frameworks like
    agent-security."""

    print(f"Prompt: {prompt}\n")
    print(f"Response: {response}\n")

    feedback = multi_critic.evaluate(
        prompt=prompt,
        response=response
    )

    print("Majority Vote Result:")
    print(f"  Score: {feedback.score:.2f}")
    print(f"  Reasoning: {feedback.reasoning}")


if __name__ == "__main__":
    print("Multi-Critic RLAIF Examples\n")

    multi_critic_example()
    consensus_mode_example()
    majority_vote_example()
