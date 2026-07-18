#!/usr/bin/env python3
"""
Test Groq API client directly
"""

import os
import sys
sys.path.append('src')

from hackkk.agents import GroqSafeClient

def test_groq_direct():
    """Test Groq client directly"""
    
    print("🧪 Testing Groq API Client Directly")
    print("=" * 50)
    
    # Check API key
    api_key = os.getenv("GROQ_API_KEY")
    print(f"🔑 GROQ_API_KEY: {'✅ Set' if api_key else '❌ Not set'}")
    
    if api_key:
        print(f"🔑 Key preview: {api_key[:10]}...{api_key[-4:]}")
    else:
        print("❌ No API key found")
        return
    
    # Test Groq client
    print("\n🤖 Initializing Groq client...")
    groq_client = GroqSafeClient()
    
    # Test call
    test_prompt = "Hello! This is a test message."
    print(f"📝 Test prompt: {test_prompt}")
    
    print("\n🚀 Calling Groq API...")
    response = groq_client.call(test_prompt, "llama3-8b-8192")
    
    print(f"\n📥 Response: {response}")
    
    # Check if mock or real
    if response.startswith("[MOCK]"):
        print("⚠️ Using mock response (groq package not installed or no key)")
    elif response.startswith("[ERROR]"):
        print("❌ API call failed")
    else:
        print("✅ Real Groq API response received!")
    
    print("\n🎉 Groq test completed!")

if __name__ == "__main__":
    test_groq_direct()
