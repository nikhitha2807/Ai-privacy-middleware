#!/usr/bin/env python3
"""
Test the complete safety pipeline with real AI integration
"""

import os
import sys
sys.path.append('src')

from hackkk.safety_crew import run_safety_pipeline

def test_complete_pipeline():
    """Test the complete safety pipeline"""
    
    print("🧪 Testing Complete Safety Pipeline")
    print("=" * 60)
    
    # Test configuration
    shield_config = {
        "EMAIL_ADDRESS": True,
        "PHONE_NUMBER": True,
        "USERNAME": False,
        "DATE_OF_BIRTH": True,
        "CREDIT_CARD": True,
        "API_KEY": True,
        "AADHAR_NUMBER": True,
        "GOV_ID": False,
    }
    
    # Test prompt with multiple PII types
    test_prompt = """Send payment to john.doe@email.com via acct123456789 using sk-mykey123 to 4532-1478-9012. 
Aadhaar: 123456789012. DOB: 01/15/1985. Call 555-123-4567 for confirmation."""
    
    print(f"📝 Test Prompt: {test_prompt}")
    print(f"⚙️ Shield Config: {shield_config}")
    
    # Test with Groq (mock if no key)
    print("\n🚀 Testing with Groq (default)...")
    try:
        result = run_safety_pipeline(
            raw_prompt=test_prompt,
            shield_config=shield_config,
            ai_provider="groq",  # Default to Groq
            model="llama3-8b-8192"
        )
        
        print(f"✅ Pipeline Status: {result.pipeline_status}")
        print(f"🛡️ Safety Score: {result.safety_score.score}/100")
        print(f"⚠️ Risk Level: {result.safety_score.risk_level}")
        print(f"🤖 AI Provider: {result.ai_provider}")
        print(f"⏱️ Processing Time: {result.processing_time:.2f}s")
        print(f"🔍 Entities Detected: {len(result.entities_detected)}")
        
        print(f"\n📝 Original: {result.raw_prompt}")
        print(f"🔒 Sanitized: {result.sanitized_prompt}")
        print(f"🤖 AI Response: {result.ai_response}")
        print(f"🧠 Reasoning: {result.safety_score.reasoning}")
        
    except Exception as e:
        print(f"❌ Pipeline failed: {str(e)}")
    
    print("\n" + "=" * 60)
    print("🎉 Safety Pipeline Test Completed!")
    
    # Check for API keys
    groq_key = os.getenv("GROQ_API_KEY")
    openai_key = os.getenv("OPENAI_API_KEY")
    
    print(f"\n🔑 API Key Status:")
    print(f"  GROQ_API_KEY: {'✅ Set' if groq_key else '❌ Not set'}")
    print(f"  OPENAI_API_KEY: {'✅ Set' if openai_key else '❌ Not set'}")
    
    if not groq_key and not openai_key:
        print("\n💡 To test with real AI responses:")
        print("  1. Set GROQ_API_KEY=g-your-key in .env")
        print("  2. Or set OPENAI_API_KEY=sk-your-key in .env")
        print("  3. Run: pip install groq openai")

if __name__ == "__main__":
    test_complete_pipeline()
