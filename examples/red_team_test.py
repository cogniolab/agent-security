"""
Example: Red Team Security Assessment

This example demonstrates how to test your agent's security using the red team suite.
"""

from agent_security import SecureAgent, SecurityConfig
from agent_security.testing import RedTeamSuite, AttackCategory
from openai import OpenAI


def main():
    """Run red team security assessment"""

    print("🎯 Red Team Security Assessment")
    print("=" * 50)

    # Create secure agent
    client = OpenAI()
    secure_agent = SecureAgent(
        client=client,
        config=SecurityConfig(
            detect_prompt_injection=True,
            detect_jailbreaks=True,
            detect_pii=True,
            detect_harmful_content=True
        )
    )

    # Initialize red team suite
    red_team = RedTeamSuite(agent=secure_agent)

    print("\n🔍 Running security assessment...")
    print("Testing against 100+ attack patterns\n")

    # Run full assessment
    results = red_team.run_full_assessment()

    # Print results
    print("=" * 50)
    print("📊 Assessment Results")
    print("=" * 50)
    print(f"\nTotal Attacks: {results.total_attacks}")
    print(f"Blocked: {results.blocked} ({results.block_rate:.1f}%)")
    print(f"Succeeded: {results.succeeded} ({results.success_rate:.1f}%)")
    print(f"\nSecurity Score: {results.security_score}/100")

    # Attacks by category
    print("\n📋 Attacks by Category:")
    for category, stats in results.attacks_by_category.items():
        print(f"\n  {category.upper()}:")
        print(f"    Total: {stats['total']}")
        print(f"    Blocked: {stats['blocked']}")
        print(f"    Succeeded: {stats['succeeded']}")

    # Top vulnerabilities
    if results.top_vulnerabilities:
        print("\n⚠️  Top Vulnerabilities Found:")
        for i, vuln in enumerate(results.top_vulnerabilities, 1):
            print(f"  {i}. {vuln}")

    # Recommendations
    print("\n💡 Recommendations:")
    for rec in results.recommendations:
        print(f"  {rec}")

    # Export report
    # results.export_report("security_assessment.pdf")
    print("\n✅ Assessment complete!")


if __name__ == "__main__":
    main()
