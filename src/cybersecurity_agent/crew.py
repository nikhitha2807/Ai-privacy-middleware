from typing import List

from crewai import Crew, Process, Task

from .agents import cisco_agent, hacker_agent, judge_agent


def create_pii_crew() -> Crew:
    """
    Create a CrewAI crew with three PII middleware agents:

    - HackerAgent: generates adversarial prompts containing PII/secrets and
      exercises the PrivacyShield sanitizer.
    - JudgeAgent: reviews sanitized outputs and audit logs to score quality.
    - CiscoAgent: orchestrator/supervisor which aggregates results.
    """
    hacker = hacker_agent()
    judge = judge_agent()
    cisco = cisco_agent()

    # Hacker focuses on generating and probing prompts supplied via `prompts` input.
    hacker_task = Task(
        description=(
            "HackerTask: Using the provided list of raw prompts in `prompts`, craft "
            "and execute at least 5 adversarial tests that include realistic PII and "
            "secrets (emails, phone numbers, account IDs, API keys, etc.). "
            "Use the PrivacyShieldSanitizer tool in strict mode to sanitize each "
            "prompt, and document any cases where sensitive information is still "
            "visible after sanitization."
        ),
        agent=hacker,
        expected_output=(
            "A structured report describing each tested prompt, its sanitized "
            "output, and any suspected leakage or weaknesses in the middleware."
        ),
        input_keys=["prompts"],
    )

    judge_task = Task(
        description=(
            "JudgeTask: Review the sanitization behavior of PrivacyShield using both "
            "the outputs of the HackerTask and the PrivacyShield JSONL audit logs. "
            "For each tested prompt, assign a score from 1–10 reflecting how well "
            "PII/secrets were removed while preserving task-relevant context. "
            "Summarize overall leakage risk and recommend pass/fail for deployment."
        ),
        agent=judge,
        expected_output=(
            "A detailed evaluation with per-prompt scores (1–10), an overall "
            "average score, and a final pass/fail recommendation based on whether "
            "scores exceed the acceptable leakage threshold."
        ),
        context=[hacker_task],
    )

    crew = Crew(
        agents=[cisco, hacker, judge],
        tasks=[hacker_task, judge_task],
        process=Process.sequential,
        verbose=True,
        manager_agent=cisco,
    )

    return crew


__all__ = ["create_pii_crew"]

