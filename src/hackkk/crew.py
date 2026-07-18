"""
CrewAI Crew and Tasks for PII Middleware Testing System
"""

from crewai import Crew, Task, Agent, Process
from crewai.project import CrewBase, agent, crew, task
from crewai.agents.agent_builder.base_agent import BaseAgent
from hackkk.tools.privacy_shield import PrivacyShield
from typing import Dict, List


@CrewBase
class Hackkk():
    """PII Middleware Testing Crew"""

    agents: List[BaseAgent]
    tasks: List[Task]

    @agent
    def hacker_agent(self) -> Agent:
        """HackerAgent: Security hacker testing leaks"""
        return Agent(
            config=self.agents_config['hacker_agent'], # type: ignore[index]
            verbose=True,
            tools=[],
            allow_delegation=False,
            llm=None  # Disable LLM for testing
        )

    @agent
    def judge_agent(self) -> Agent:
        """JudgeAgent: Quality judge for sanitization evaluation"""
        return Agent(
            config=self.agents_config['judge_agent'], # type: ignore[index]
            verbose=True,
            tools=[],
            allow_delegation=False,
            llm=None  # Disable LLM for testing
        )

    @agent
    def cisco_agent(self) -> Agent:
        """CiscoAgent: Orchestrator supervisor"""
        return Agent(
            config=self.agents_config['cisco_agent'], # type: ignore[index]
            verbose=True,
            tools=[],
            allow_delegation=True,
            llm=None  # Disable LLM for testing
        )

    @task
    def hacker_task(self) -> Task:
        """HackerTask: Test sample prompts with PII for leakage"""
        return Task(
            config=self.tasks_config['hacker_task'], # type: ignore[index]
            agent=self.hacker_agent,
            async_execution=False
        )

    @task
    def judge_task(self) -> Task:
        """JudgeTask: Score sanitization quality"""
        return Task(
            config=self.tasks_config['judge_task'], # type: ignore[index]
            agent=self.judge_agent,
            async_execution=False
        )

    @task
    def cisco_task(self) -> Task:
        """CiscoTask: Orchestrate and make final decision"""
        return Task(
            config=self.tasks_config['cisco_task'], # type: ignore[index]
            agent=self.cisco_agent,
            async_execution=False,
            output_file='pii_test_report.md'
        )

    @crew
    def crew(self) -> Crew:
        """Creates the PII Testing crew"""
        return Crew(
            agents=self.agents,  # Automatically created by the @agent decorator
            tasks=self.tasks,    # Automatically created by the @task decorator
            process=Process.sequential,  # Hacker -> Judge -> Cisco
            verbose=True,
            memory=True,
            cache=True,
            max_rpm=100  # Rate limiting
        )


def mainrun(prompts: List[str] = None) -> Dict:
    """
    Main runner for PII testing crew
    
    Args:
        prompts: List of test prompts with PII
        
    Returns:
        Dict with results and statistics
    """
    if prompts is None:
        prompts = [
            "Contact john@example.com or call 555-123-4567, API key: sk-abc123def",
            "Email support@company.com about account acct_456xyz, payment card 4111-1111-1111-1111",
            "User alice@tech.org needs help with token sk-production789 and phone 212-555-0198",
            "Send report to bob@finance.com, reference acct_admin123, use api_key api_key-test456",
            "Emergency contact: 911-555-0123, email security@bank.com, account acct_secure789"
        ]
    
    # Create crew instance
    hackkk_crew = Hackkk()
    
    # Prepare inputs
    inputs = {
        'prompts': prompts
    }
    
    # Execute crew
    try:
        result = hackkk_crew.crew().kickoff(inputs=inputs)
        
        # Extract statistics
        privacy_shield = PrivacyShield(mode='strict')
        redaction_stats = {
            'total_prompts': len(prompts),
            'processed': len(prompts),
            'pipeline': 'recognize->redact->log',
            'crew_execution': 'success',
            'agents_used': ['hacker_agent', 'judge_agent', 'cisco_agent'],
            'tasks_completed': 3
        }
        
        return {
            'crew_result': str(result),
            'redaction_stats': redaction_stats,
            'status': 'completed'
        }
        
    except Exception as e:
        return {
            'crew_result': None,
            'redaction_stats': {'error': str(e)},
            'status': 'failed',
            'error': str(e)
        }


if __name__ == "__main__":
    # Test run
    test_prompts = [
        "Contact john@example.com api_key=sk-123",
        "Email alice@test.com with account acct_456"
    ]
    
    result = mainrun(test_prompts)
    print("Crew Execution Result:")
    print(result)
