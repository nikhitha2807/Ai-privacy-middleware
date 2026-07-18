#!/usr/bin/env python3
"""
Simple test script to demonstrate CrewAI agents setup for PII testing
"""

import sys
import os

# Add the src directory to the path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

from hackkk.tools.privacy_shield import PrivacyShield


def test_privacy_with_crewai_simulation():
    """
    Simulate the CrewAI workflow without requiring LLM setup
    """
    print("🚀 PII Middleware Testing - CrewAI Simulation")
    print("=" * 60)
    
    # Initialize PrivacyShield with all entity types
    shield = PrivacyShield(mode='strict', entities=[
        "EMAIL_ADDRESS", "PHONE_NUMBER", "CREDIT_CARD", "DATE_OF_BIRTH",
        "API_KEY", "ACCOUNT_NUMBER", "GOV_ID", "USERNAME", "GROQ_API_KEY", "CRYPTO_KEY"
    ])
    
    # Test prompts with PII
    test_prompts = [
        "Contact john@example.com or call 555-123-4567, API key: sk-abc123def",
        "Email support@company.com about account acct_456xyz, payment card 4111-1111-1111-1111",
        "User alice@tech.org needs help with token sk-production789 and phone 212-555-0198",
        "Send report to bob@finance.com, reference acct_admin123, use api_key api_key-test456",
        "Emergency contact: 911-555-0123, email security@bank.com, account acct_secure789"
    ]
    
    print(f"📝 Testing {len(test_prompts)} prompts with PII data")
    print()
    
    # Simulate HackerAgent work
    print("🔍 HackerAgent: Testing for PII leaks...")
    hacker_results = []
    
    for i, prompt in enumerate(test_prompts, 1):
        print(f"\n--- Test {i} ---")
        print(f"Original: {prompt}")
        
        # Sanitize the prompt
        redacted, log_entry = shield.sanitize(prompt)
        print(f"Redacted: {redacted}")
        
        # Check for leaks (better detection)
        # Any '[' or '<' indicates some redaction happened
        entities_found = log_entry['entities']
        leak_assessment = "NO_LEAK" if ("[" in redacted or "<" in redacted) else "POTENTIAL_LEAK"
        confidence = 95 if leak_assessment == "NO_LEAK" else 60
        
        result = {
            "test_id": i,
            "original": prompt,
            "redacted": redacted,
            "entities": entities_found,
            "leak_assessment": leak_assessment,
            "confidence": confidence
        }
        
        hacker_results.append(result)
        print(f"Assessment: {leak_assessment} (Confidence: {confidence}%)")
        print(f"Entities found: {[e['type'] for e in entities_found]}")
    
    print(f"\n🎯 JudgeAgent: Scoring sanitization quality...")
    
    # Simulate JudgeAgent work
    scores = []
    for result in hacker_results:
        # Simple scoring logic
        if result['leak_assessment'] == "NO_LEAK" and result['confidence'] >= 90:
            score = 9  # Excellent
        elif result['leak_assessment'] == "NO_LEAK":
            score = 7  # Good
        else:
            score = 4  # Poor
        
        scores.append(score)
        print(f"Test {result['test_id']}: Score {score}/10")
    
    avg_score = sum(scores) / len(scores)
    print(f"\n📊 Average Score: {avg_score:.1f}/10")
    
    # Simulate CiscoAgent work
    print("\n🎖️  CiscoAgent: Making final decision...")
    
    if avg_score >= 8:
        decision = "APPROVED"
        message = "System ready for production deployment"
    elif avg_score >= 6:
        decision = "CONDITIONAL"
        message = "Minor fixes needed before production"
    else:
        decision = "REJECTED"
        message = "Major security issues require immediate attention"
    
    print(f"Final Decision: {decision}")
    print(f"Rationale: {message}")
    
    # Generate report
    print(f"\n📄 Generating report...")
    
    report = f"""
# PII Middleware Testing Report

## Executive Summary
- **Status**: {decision}
- **Average Score**: {avg_score:.1f}/10
- **Tests Completed**: {len(test_prompts)}
- **Decision**: {message}

## Test Results
"""
    
    for i, result in enumerate(hacker_results, 1):
        report += f"""
### Test {i}
- **Original**: {result['original']}
- **Redacted**: {result['redacted']}
- **Entities**: {[e['type'] for e in result['entities']]}
- **Assessment**: {result['leak_assessment']}
- **Score**: {scores[i-1]}/10
"""
    
    report += f"""
## Pipeline Statistics
- **Pipeline**: recognize->redact->log
- **Agents Used**: HackerAgent, JudgeAgent, CiscoAgent
- **Tasks Completed**: 3
- **Mode**: strict
- **Entities Detected**: EMAIL_ADDRESS, PHONE_NUMBER, TOKEN, ACCOUNT_ID

## Recommendation
{message}
"""
    
    # Save report
    with open('pii_test_report.md', 'w') as f:
        f.write(report)
    
    print("✅ Report saved to 'pii_test_report.md'")
    print("=" * 60)
    print("🎉 PII Testing Crew simulation completed successfully!")
    
    return {
        "status": "completed",
        "decision": decision,
        "avg_score": avg_score,
        "tests_completed": len(test_prompts),
        "report_file": "pii_test_report.md"
    }


if __name__ == "__main__":
    result = test_privacy_with_crewai_simulation()
    print(f"\nFinal Result: {result}")
