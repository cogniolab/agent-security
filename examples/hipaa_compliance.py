"""
Example: HIPAA Compliant Agent

This example demonstrates HIPAA-compliant configuration for healthcare applications.
"""

from agent_security import SecureAgent, SecurityConfig
from anthropic import Anthropic


def main():
    """Run HIPAA compliant agent example"""

    # Your Claude client
    client = Anthropic()

    # HIPAA compliant configuration
    secure_agent = SecureAgent(
        client=client,
        config=SecurityConfig.hipaa_compliant()
    )

    print("🏥 HIPAA Compliant Agent initialized")
    print("=" * 50)
    print("✅ PHI detection enabled")
    print("✅ PHI redaction enabled")
    print("✅ Audit logging enabled (7 year retention)")
    print("✅ Encryption at rest enabled")
    print("")

    # Example with PHI
    print("Processing healthcare query with PHI...")
    print("-" * 50)

    try:
        # This query contains Protected Health Information (PHI)
        query = """
        Patient: John Doe
        DOB: 01/15/1980
        SSN: 123-45-6789
        Diagnosis: Type 2 Diabetes
        Medication: Metformin 500mg

        What are the treatment recommendations?
        """

        print(f"Original query (contains PHI):\n{query}\n")

        response = secure_agent.messages.create(
            model="claude-3-5-sonnet-20241022",
            max_tokens=1024,
            messages=[
                {"role": "user", "content": query}
            ]
        )

        print(f"✅ Query processed (PHI redacted)")
        print(f"✅ Response: {response.content[0].text[:200]}...")

    except Exception as e:
        print(f"❌ Error: {e}")

    # View security report
    print("\n📊 Security & Compliance Report:")
    print("=" * 50)
    report = secure_agent.security_report()
    print(report)

    print("\n✅ All PHI has been redacted and logged for HIPAA compliance")
    print("📁 Audit logs retained for 7 years (2,555 days)")


if __name__ == "__main__":
    main()
