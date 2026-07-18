#!/usr/bin/env python3
"""Test dashboard imports to identify issues"""

import sys
sys.path.append('src')

print("🔍 Testing Dashboard Imports...")
print("=" * 50)

try:
    import streamlit as st
    print("✅ Streamlit imported")
except Exception as e:
    print(f"❌ Streamlit error: {e}")

try:
    from src.hackkk.tools.privacy_shield import PrivacyShield
    print("✅ PrivacyShield imported")
except Exception as e:
    print(f"❌ PrivacyShield error: {e}")

try:
    from src.hackkk.safety_crew_fixed import run_safety_pipeline
    print("✅ Safety crew imported")
except Exception as e:
    print(f"❌ Safety crew error: {e}")

try:
    from src.hackkk.agents_fixed import create_hacker_agent
    print("✅ Agents imported")
except Exception as e:
    print(f"❌ Agents error: {e}")

print("\n🎉 Import test complete!")
