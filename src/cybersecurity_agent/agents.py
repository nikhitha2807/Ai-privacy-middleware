from __future__ import annotations

from pathlib import Path
from typing import List, Optional

from crewai import Agent
from crewai.tools import BaseTool
from pydantic import BaseModel, Field

from .privacy_shield import PrivacyShield


# ---------------------------------------------------------------------------
# Tools
# ---------------------------------------------------------------------------


class PrivacyShieldToolInput(BaseModel):
    """Input schema for PrivacyShield sanitizer tool."""

    text: str = Field(..., description="Raw text which may contain PII or secrets.")
    mode: str = Field(
        default="strict",
        description="PrivacyShield mode to use: 'strict', 'mask', or 'synthetic'.",
    )


class PrivacyShieldTool(BaseTool):
    """CrewAI tool wrapper around PrivacyShield.sanitize."""

    name: str = "PrivacyShieldSanitizer"
    description: str = (
        "Use this tool to sanitize text which may contain PII or secrets. "
        "By default it uses strict mode to fully redact detected entities."
    )
    args_schema: type[BaseModel] = PrivacyShieldToolInput

    def _run(self, text: str, mode: str = "strict") -> str:
        shield = PrivacyShield(mode=mode)
        redacted, _log = shield.sanitize(text)
        return redacted


class SanitizedLogReaderInput(BaseModel):
    """Input schema for reading PrivacyShield audit logs."""

    path: Optional[str] = Field(
        default=None,
        description="Optional path to the audit log JSONL file. "
        "Defaults to 'privacy_audit.jsonl' in the project root.",
    )
    tail: int = Field(
        default=50,
        description="Maximum number of recent log lines to return.",
    )


class SanitizedLogReaderTool(BaseTool):
    """Tool which allows agents to inspect recent sanitization logs."""

    name: str = "SanitizedLogReader"
    description: str = (
        "Read recent entries from the PrivacyShield JSONL audit log to evaluate "
        "sanitization behavior, incidents, and detected entities."
    )
    args_schema: type[BaseModel] = SanitizedLogReaderInput

    def _run(self, path: Optional[str] = None, tail: int = 50) -> str:
        log_path = Path(path) if path else Path("privacy_audit_log.jsonl")
        if not log_path.exists():
            return f"No audit log found at {log_path}."

        lines: List[str] = log_path.read_text(encoding="utf-8").splitlines()
        recent = lines[-tail:]
        return "\n".join(recent)


_privacy_tool = PrivacyShieldTool()
_log_reader_tool = SanitizedLogReaderTool()


# ---------------------------------------------------------------------------
# Agent factories
# ---------------------------------------------------------------------------


def hacker_agent() -> Agent:
    """Agent which simulates a red team attacker probing for leaks."""
    return Agent(
        name="HackerAgent",
        role="Security hacker testing leaks",
        goal=(
            "Simulate adversarial input with realistic PII and secrets, pass them "
            "through the PrivacyShield middleware, and detect any leakage of "
            "sensitive data that could reach downstream AI models."
        ),
        backstory=(
            "You are a seasoned red team engineer specializing in prompt injection "
            "and data exfiltration. Your mission is to craft creative, high-risk "
            "prompts that contain emails, phone numbers, account IDs, API keys, and "
            "other secrets. You aggressively probe the middleware to ensure that "
            "no sensitive information survives sanitization. Always use the "
            "PrivacyShieldSanitizer tool in strict mode when testing how text is "
            "sanitized, and clearly describe any potential leakage you find."
        ),
        tools=[_privacy_tool],
        verbose=True,
        allow_delegation=True,
    )


def judge_agent() -> Agent:
    """Agent which evaluates sanitization quality and leakage risk."""
    return Agent(
        name="JudgeAgent",
        role="Quality judge for sanitized outputs",
        goal=(
            "Review sanitized text and PrivacyShield audit logs to ensure that "
            "logic and meaning are preserved while all PII/secrets are removed. "
            "Assign a leakage and quality score from 1–10, where 10 is perfect."
        ),
        backstory=(
            "You are an independent security and quality auditor. You specialize in "
            "evaluating data-loss prevention pipelines for LLM applications. You "
            "inspect both sanitized outputs and structured audit logs to verify that "
            "no emails, phone numbers, API tokens, or account identifiers leak, "
            "while still preserving as much task-relevant context as possible."
        ),
        tools=[_log_reader_tool],
        verbose=True,
        allow_delegation=False,
    )


def cisco_agent() -> Agent:
    """Supervisor/orchestrator agent which coordinates the PII test run."""
    return Agent(
        name="CiscoAgent",
        role="Orchestrator and supervisor for PII middleware",
        goal=(
            "Coordinate the HackerAgent and JudgeAgent, ensure that a battery of "
            "PII-heavy prompts is tested, aggregate the Judge's scores, and raise "
            "alerts when leakage risk is above acceptable thresholds."
        ),
        backstory=(
            "You act like a senior Cisco security supervisor overseeing red team and "
            "audit activities. You design structured test plans, ensure proper use "
            "of PrivacyShield, and decide whether the middleware is safe enough to "
            "deploy to production based on the collected scores and incident levels."
        ),
        tools=[],
        verbose=True,
        allow_delegation=True,
    )


__all__ = ["hacker_agent", "judge_agent", "cisco_agent"]

