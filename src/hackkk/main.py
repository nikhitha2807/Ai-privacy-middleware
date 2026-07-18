#!/usr/bin/env python
import sys
import warnings

from datetime import datetime

from hackkk.crew import Hackkk, mainrun

warnings.filterwarnings("ignore", category=SyntaxWarning, module="pysbd")

# This main file is intended to be a way for you to run your
# crew locally, so refrain from adding unnecessary logic into this file.
# Replace with inputs you want to test with, it will automatically
# interpolate any tasks and agents information


def run():
    """
    Run the PII testing crew.
    """
    # Sample prompts with PII for testing
    test_prompts = [
        "Contact john@example.com or call 555-123-4567, API key: sk-abc123def",
        "Email support@company.com about account acct_456xyz, payment card 4111-1111-1111-1111",
        "User alice@tech.org needs help with token sk-production789 and phone 212-555-0198",
        "Send report to bob@finance.com, reference acct_admin123, use api_key api_key-test456",
        "Emergency contact: 911-555-0123, email security@bank.com, account acct_secure789"
    ]
    
    inputs = {
        'prompts': test_prompts
    }

    try:
        print("🚀 Starting PII Middleware Testing Crew...")
        print(f"📝 Testing {len(test_prompts)} prompts with PII data")
        print("=" * 60)
        
        # Use the mainrun function from crew.py
        result = mainrun(test_prompts)
        
        print("=" * 60)
        print("📊 Execution Results:")
        print(f"Status: {result.get('status', 'unknown')}")
        print(f"Pipeline: {result.get('redaction_stats', {}).get('pipeline', 'unknown')}")
        print(f"Agents: {result.get('redaction_stats', {}).get('agents_used', [])}")
        print(f"Tasks completed: {result.get('redaction_stats', {}).get('tasks_completed', 0)}")
        
        if result.get('status') == 'completed':
            print("✅ PII Testing Crew completed successfully!")
            print("📄 Check 'pii_test_report.md' for detailed analysis")
        else:
            print("❌ Crew execution failed")
            if 'error' in result:
                print(f"Error: {result['error']}")
        
        return result
        
    except Exception as e:
        raise Exception(f"An error occurred while running the crew: {e}")


def train():
    """
    Train the crew for a given number of iterations.
    """
    test_prompts = [
        "Contact john@example.com api_key=sk-123",
        "Email alice@test.com with account acct_456"
    ]
    
    inputs = {
        "prompts": test_prompts
    }
    try:
        Hackkk().crew().train(n_iterations=int(sys.argv[1]), filename=sys.argv[2], inputs=inputs)

    except Exception as e:
        raise Exception(f"An error occurred while training the crew: {e}")

def replay():
    """
    Replay the crew execution from a specific task.
    """
    try:
        Hackkk().crew().replay(task_id=sys.argv[1])

    except Exception as e:
        raise Exception(f"An error occurred while replaying the crew: {e}")

def test():
    """
    Test the crew execution and returns the results.
    """
    test_prompts = [
        "Contact john@example.com api_key=sk-123",
        "Email alice@test.com with account acct_456"
    ]

    inputs = {
        "prompts": test_prompts
    }

    try:
        Hackkk().crew().test(n_iterations=int(sys.argv[1]), eval_llm=sys.argv[2], inputs=inputs)

    except Exception as e:
        raise Exception(f"An error occurred while testing the crew: {e}")

def run_with_trigger():
    """
    Run the crew with trigger payload.
    """
    import json

    if len(sys.argv) < 2:
        raise Exception("No trigger payload provided. Please provide JSON payload as argument.")

    try:
        trigger_payload = json.loads(sys.argv[1])
    except json.JSONDecodeError:
        raise Exception("Invalid JSON payload provided as argument")

    # Extract prompts from trigger or use defaults
    prompts = trigger_payload.get('prompts', [
        "Contact john@example.com api_key=sk-123",
        "Email alice@test.com with account acct_456"
    ])

    inputs = {
        "prompts": prompts,
        "crewai_trigger_payload": trigger_payload
    }

    try:
        print("🚀 Running PII Testing Crew with trigger payload...")
        result = Hackkk().crew().kickoff(inputs=inputs)
        return result
    except Exception as e:
        raise Exception(f"An error occurred while running the crew with trigger: {e}")


if __name__ == "__main__":
    # Run the PII testing crew
    run()
