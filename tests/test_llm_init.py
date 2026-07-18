from crewai.llm import LLM
import os

try:
    print("Attempting to initialize LLM...")
    llm = LLM(
        model="groq/llama-3.1-8b-instant",
        api_key="gsk_dummy",
        temperature=0.1
    )
    print("✅ LLM initialized successfully!")
except Exception as e:
    print(f"❌ Error: {e}")
    import traceback
    traceback.print_exc()
