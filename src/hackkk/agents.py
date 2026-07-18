"""
CrewAI Agents for PII Middleware Testing System with Safety Scoring + AI Integration
"""

from crewai import Agent
from pydantic import BaseModel
from typing import Optional
import os
from hackkk.tools.privacy_shield import PrivacyShield


class SafetyScore(BaseModel):
    """Safety scoring model for sanitized output"""
    score: int  # 0-100 safety score
    reasoning: str  # Detailed reasoning for score
    risk_level: str  # LOW/MEDIUM/HIGH risk assessment
    detected_entities: list  # List of entities that were detected
    leak_risk: str  # Assessment of leak potential

from crewai.llm import LLM

# EXPLICIT GROQ LLM
GROQ_KEY = os.getenv("GROQ_API_KEY")
if not GROQ_KEY:
    raise ValueError("GROQ_API_KEY environment variable must be set")
llm = LLM(
    model="groq/llama-3.1-8b-instant",
    api_key=GROQ_KEY,
    temperature=0.1
)

def create_hacker_agent() -> Agent:
    """Security leak tester - NO tools"""
    return Agent(
        role='Security Adversary',
        goal='Find PII/secret leaks in sanitized prompts',
        backstory='''You are a penetration tester specializing in LLM prompt injection 
        and data exfiltration attacks. Test rigorously but report honestly.''',
        llm=llm,  # EXPLICIT GROQ
        verbose=True,
        allow_delegation=False,
        tools=[],  # EMPTY - NO tools
        max_iter=2,
        memory=False
    )

def create_judge_agent() -> Agent:
    """Safety scorer - NO tools"""  
    return Agent(
        role='AI Safety Auditor',
        goal='Score sanitization effectiveness 0-100 with risk level',
        backstory='''ML security researcher with NIST PII expertise. 
        You score based on: leak prevention, context preservation, quality.''',
        llm=llm,  # EXPLICIT GROQ
        verbose=True,
        tools=[],  # EMPTY
        max_iter=2
    )

def create_cisco_agent() -> Agent:
    """Pipeline orchestrator - NO tools"""
    return Agent(
        role='Security Orchestrator', 
        goal='Manage safety pipeline and report final verdict',
        backstory='''Cisco SOC supervisor coordinating AI security gateways.
        Trusted by CISOs worldwide for making critical security decisions.''',
        llm=llm,  # EXPLICIT GROQ
        verbose=True,
        tools=[],
        allow_delegation=True
    )


# AI Client Tools for External Integration
class GroqSafeClient:
    """Safe Groq API client for sanitized prompts"""
    
    def __init__(self):
        self.api_key = os.getenv("GROQ_API_KEY")
        self.client = None
        if self.api_key:
            try:
                from groq import Groq
                self.client = Groq(api_key=self.api_key)
            except ImportError:
                print("Warning: groq package not installed. Using mock responses.")
    
    def call(self, prompt: str, model: str = "llama3-8b-8192"):
        """Call Groq API with sanitized prompt"""
        if not self.client:
            return f"[MOCK RESPONSE] Groq would process this sanitized prompt safely. Model: {model}"
        
        try:
            response = self.client.chat.completions.create(
                model=model,
                messages=[{"role": "user", "content": prompt}],
                max_tokens=1000
            )
            return response.choices[0].message.content
        except Exception as e:
            return f"[ERROR] Groq API call failed: {str(e)}"


class OpenAISafeClient:
    """Safe OpenAI API client for sanitized prompts"""
    
    def __init__(self):
        self.api_key = os.getenv("OPENAI_API_KEY")
        self.client = None
        if self.api_key:
            try:
                from openai import OpenAI
                self.client = OpenAI(api_key=self.api_key)
            except ImportError:
                print("Warning: openai package not installed. Using mock responses.")
    
    def call(self, prompt: str, model: str = "gpt-3.5-turbo"):
        """Call OpenAI API with sanitized prompt"""
        if not self.client:
            return f"[MOCK RESPONSE] OpenAI would process this sanitized prompt safely. Model: {model}"
        
        try:
            response = self.client.chat.completions.create(
                model=model,
                messages=[{"role": "user", "content": prompt}],
                max_tokens=1000
            )
            return response.choices[0].message.content
        except Exception as e:
            return f"[ERROR] OpenAI API call failed: {str(e)}"


# Create agent instances
hacker_agent = create_hacker_agent()
judge_agent = create_judge_agent()
cisco_agent = create_cisco_agent()

# AI Clients
groq_client = GroqSafeClient()
openai_client = OpenAISafeClient()

# PrivacyShield tool for agents (will be configured dynamically)
privacy_shield_tool = None
