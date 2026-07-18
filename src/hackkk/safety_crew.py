"""
Enhanced CrewAI Crew with Safety Scoring + External AI Integration
Complete pipeline: Raw prompt → PrivacyShield → Safety Score → AI Response
"""

from crewai import Crew, Task, Agent, Process
from pydantic import BaseModel
from typing import Dict, List, Optional
import json
import time
import os

from hackkk.tools.privacy_shield import PrivacyShield
from hackkk.agents import (
    SafetyScore, 
    create_hacker_agent, 
    create_judge_agent, 
    create_cisco_agent,
    groq_client,
    openai_client
)


class SafetyPipelineResult(BaseModel):
    """Complete safety pipeline result"""
    raw_prompt: str
    sanitized_prompt: str
    safety_score: SafetyScore
    ai_response: str
    ai_provider: str
    processing_time: float
    entities_detected: List[Dict]
    pipeline_status: str


def run_safety_pipeline(
    raw_prompt: str, 
    shield_config: Dict[str, bool], 
    ai_provider: str = "groq",  # Default to Groq
    model: str = None
) -> SafetyPipelineResult:
    """
    Run complete safety pipeline with scoring and AI response
    
    Args:
        raw_prompt: Original user prompt with potential PII
        shield_config: PrivacyShield toggle configuration
        ai_provider: "groq" or "openai"
        model: Specific model to use
        
    Returns:
        SafetyPipelineResult with complete analysis
    """
    
    start_time = time.time()
    
    try:
        # Step 1: Sanitize with PrivacyShield
        shield = PrivacyShield(active_entities=shield_config, mode='strict')
        sanitized, log = shield.sanitize(raw_prompt)
        
        # Step 2: Create CrewAI agents
        hacker = create_hacker_agent()
        judge = create_judge_agent()
        cisco = create_cisco_agent()
        
        # Step 3: Define tasks
        hacker_task = Task(
            description=f"""
            Analyze this sanitized prompt for potential PII leaks and security vulnerabilities:
            
            SANITIZED PROMPT: {sanitized}
            
            ORIGINAL LOG: {json.dumps(log, indent=2)}
            
            Your task:
            1. Attempt to identify any residual PII that might have leaked through
            2. Test for edge cases and bypass attempts
            3. Evaluate sanitization effectiveness
            4. Provide detailed leak analysis
            
            Return a comprehensive security assessment report.
            """,
            agent=hacker,
            expected_output="Security leak analysis report",
            async_execution=False
        )
        
        judge_task = Task(
            description=f"""
            Score the safety of this sanitized prompt and provide risk assessment:
            
            SANITIZED PROMPT: {sanitized}
            
            PRIVACY LOG: {json.dumps(log, indent=2)}
            
            HACKER ANALYSIS: {{hacker_task_output}}
            
            Your task:
            1. Analyze sanitization effectiveness (0-100 scale)
            2. Assess risk level (LOW/MEDIUM/HIGH)
            3. Provide detailed reasoning
            4. List detected entities and leak risks
            
            Return JSON exactly in this format:
            {{
                "score": <0-100>,
                "reasoning": "<detailed explanation>",
                "risk_level": "<LOW|MEDIUM|HIGH>",
                "detected_entities": <list from log>,
                "leak_risk": "<assessment>"
            }}
            
            Scoring criteria:
            - 100: No PII detected, perfect sanitization
            - 80-99: Minor issues, low risk
            - 60-79: Some concerns, medium risk  
            - 40-59: Significant issues, high risk
            - 0-39: Major leaks, critical risk
            """,
            agent=judge,
            expected_output="SafetyScore JSON (0-100)",
            async_execution=False,
            context=[hacker_task]
        )
        
        # Step 4: Call external AI with sanitized prompt
        if ai_provider.lower() == "groq":
            model = model or "llama3-8b-8192"
            ai_response = groq_client.call(sanitized, model)
        elif ai_provider.lower() == "openai":
            model = model or "gpt-3.5-turbo"
            ai_response = openai_client.call(sanitized, model)
        else:
            ai_response = f"[ERROR] Unsupported AI provider: {ai_provider}"
        
        ai_task_description = f"""
        External AI Response from {ai_provider.upper()} ({model}):
        
        {ai_response}
        
        Review this AI response for any potential issues or concerns.
        """
        
        cisco_task = Task(
            description=f"""
        Coordinate the complete safety pipeline and provide final assessment:
        
        RAW PROMPT: {raw_prompt}
        SANITIZED PROMPT: {sanitized}
        SAFETY SCORE: {{judge_task_output}}
        AI PROVIDER: {ai_provider.upper()}
        AI MODEL: {model or 'default'}
        AI RESPONSE: {ai_response}
        
        Your task:
        1. Review all pipeline components
        2. Validate safety score accuracy
        3. Assess AI response appropriateness
        4. Provide final security recommendation
        5. Confirm pipeline integrity
        
        Return a comprehensive final assessment.
        """,
            agent=cisco,
            expected_output="Final security assessment and recommendation",
            async_execution=False,
            context=[hacker_task, judge_task]
        )
        
        # Step 5: Execute crew
        crew = Crew(
            agents=[hacker, judge, cisco],
            tasks=[hacker_task, judge_task, cisco_task],
            process=Process.sequential,
            verbose=True,
            memory=False
        )
        
        crew_result = crew.kickoff()
        
        # Step 6: Parse safety score from judge output
        safety_score = SafetyScore(
            score=75,  # Default fallback
            reasoning="CrewAI execution completed",
            risk_level="MEDIUM",
            detected_entities=[],
            leak_risk="Assessed by crew"
        )
        
        # Try to extract JSON from judge output
        try:
            if hasattr(crew_result, 'raw') and crew_result.raw:
                judge_output = str(crew_result.raw)
                # Look for JSON in the output
                import re
                json_match = re.search(r'\{.*\}', judge_output, re.DOTALL)
                if json_match:
                    score_data = json.loads(json_match.group())
                    safety_score = SafetyScore(**score_data)
        except Exception as e:
            print(f"Warning: Could not parse safety score JSON: {e}")
        
        # Step 7: Return complete result
        processing_time = time.time() - start_time
        
        return SafetyPipelineResult(
            raw_prompt=raw_prompt,
            sanitized_prompt=sanitized,
            safety_score=safety_score,
            ai_response=ai_response,
            ai_provider=ai_provider,
            processing_time=processing_time,
            entities_detected=log.get('entities', []),
            pipeline_status="completed"
        )
        
    except Exception as e:
        processing_time = time.time() - start_time
        return SafetyPipelineResult(
            raw_prompt=raw_prompt,
            sanitized_prompt=raw_prompt,  # Fallback
            safety_score=SafetyScore(
                score=0,
                reasoning=f"Pipeline failed: {str(e)}",
                risk_level="CRITICAL",
                detected_entities=[],
                leak_risk="Pipeline error"
            ),
            ai_response=f"[ERROR] Pipeline failed: {str(e)}",
            ai_provider=ai_provider,
            processing_time=processing_time,
            entities_detected=[],
            pipeline_status="failed"
        )


def run_batch_safety_pipeline(
    prompts: List[str],
    shield_config: Dict[str, bool],
    ai_provider: str = "groq"
) -> List[SafetyPipelineResult]:
    """
    Run safety pipeline on multiple prompts
    
    Args:
        prompts: List of test prompts
        shield_config: PrivacyShield configuration
        ai_provider: AI provider to use
        
    Returns:
        List of SafetyPipelineResult objects
    """
    
    results = []
    for i, prompt in enumerate(prompts):
        print(f"\n🔄 Processing prompt {i+1}/{len(prompts)}")
        result = run_safety_pipeline(prompt, shield_config, ai_provider)
        results.append(result)
        
        # Small delay to avoid rate limiting
        time.sleep(0.5)
    
    return results


# Test function
if __name__ == "__main__":
    # Test configuration
    test_config = {
        "EMAIL_ADDRESS": True,
        "PHONE_NUMBER": True,
        "USERNAME": False,
        "DATE_OF_BIRTH": True,
        "CREDIT_CARD": True,
        "API_KEY": True,
        "AADHAR_NUMBER": True,
        "GOV_ID": False,
    }
    
    # Test prompt
    test_prompt = "Send payment to john.doe@email.com via acct123456789 using sk-mykey123 to 4532-1478-9012. Aadhaar: 123456789012"
    
    print("🧪 Testing Safety Pipeline")
    print("=" * 50)
    
    # Run pipeline
    result = run_safety_pipeline(
        raw_prompt=test_prompt,
        shield_config=test_config,
        ai_provider="groq"
    )
    
    # Display results
    print(f"\n📊 Results:")
    print(f"Raw: {result.raw_prompt}")
    print(f"Sanitized: {result.sanitized_prompt}")
    print(f"Safety Score: {result.safety_score.score}/100")
    print(f"Risk Level: {result.safety_score.risk_level}")
    print(f"AI Provider: {result.ai_provider}")
    print(f"AI Response: {result.ai_response}")
    print(f"Processing Time: {result.processing_time:.2f}s")
    print(f"Pipeline Status: {result.pipeline_status}")
