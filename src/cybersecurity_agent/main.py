#!/usr/bin/env python
import sys
import warnings

from datetime import datetime

from cybersecurity_agent.crew import create_pii_crew

warnings.filterwarnings("ignore", category=SyntaxWarning, module="pysbd")

# This main file is intended to be a way for you to run your
# crew locally, so refrain from adding unnecessary logic into this file.


def run():
    """
    Run the PII middleware testing crew.
    """
    # Default sample prompts including PII/secrets for the HackerAgent to probe.
    prompts = [
        "Contact john@example.com api_key=sk-123",
        "Call me at 555-123-4567, account acct_999999",
        "My token is api_key-SECRET-ABC, please use it",
        "Customer email alice@example.org with card 4242 4242 4242 4242",
        "Customer email alice@example.org with card 4242 4242 4242 4242",
        "Dev key sk-xyz987 for staging, don't leak this",
        "My DOB is 10/05/1990, please update my profile",
    ]

    inputs = {"prompts": prompts, "current_year": str(datetime.now().year)}

    try:
        create_pii_crew().kickoff(inputs=inputs)
    except Exception as e:
        raise Exception(f"An error occurred while running the PII crew: {e}")


def train():
    """
    Train the crew for a given number of iterations.
    """
    inputs = {
        "topic": "AI LLMs",
        'current_year': str(datetime.now().year)
    }
    try:
        CybersecurityAgent().crew().train(n_iterations=int(sys.argv[1]), filename=sys.argv[2], inputs=inputs)

    except Exception as e:
        raise Exception(f"An error occurred while training the crew: {e}")

def replay():
    """
    Replay the crew execution from a specific task.
    """
    try:
        CybersecurityAgent().crew().replay(task_id=sys.argv[1])

    except Exception as e:
        raise Exception(f"An error occurred while replaying the crew: {e}")

def test():
    """
    Test the crew execution and returns the results.
    """
    inputs = {
        "topic": "AI LLMs",
        "current_year": str(datetime.now().year)
    }

    try:
        CybersecurityAgent().crew().test(n_iterations=int(sys.argv[1]), eval_llm=sys.argv[2], inputs=inputs)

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

    inputs = {
        "crewai_trigger_payload": trigger_payload,
        "topic": "",
        "current_year": ""
    }

    try:
        result = CybersecurityAgent().crew().kickoff(inputs=inputs)
        return result
    except Exception as e:
        raise Exception(f"An error occurred while running the crew with trigger: {e}")
