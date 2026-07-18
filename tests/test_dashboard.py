#!/usr/bin/env python3
"""
Test script to verify dashboard functionality before running Streamlit
"""

import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

from hackkk.tools.privacy_shield import PrivacyShield
import json


def test_dashboard_data_sources():
    """Test that all data sources for dashboard work"""
    print("🧪 Testing Dashboard Data Sources")
    print("=" * 50)
    
    # Test 1: PrivacyShield functionality
    print("1. Testing PrivacyShield...")
    try:
        shield = PrivacyShield(mode='strict')
        test_text = "Contact john@example.com or call 555-123-4567, API key: sk-abc123def"
        redacted, log_entry = shield.sanitize(test_text)
        print(f"   ✅ PrivacyShield working - {len(log_entry['entities'])} entities detected")
    except Exception as e:
        print(f"   ❌ PrivacyShield failed: {str(e)}")
        return False
    
    # Test 2: Generate sample audit logs
    print("2. Generating sample audit logs...")
    try:
        samples = [
            "Email alice@tech.org about account acct_12345",
            "Call 212-555-0198 for support with token sk-production789",
            "Payment card 4111-1111-1111-1111 expired"
        ]
        
        for sample in samples:
            shield.sanitize(sample)
        
        print("   ✅ Sample audit logs generated")
    except Exception as e:
        print(f"   ❌ Failed to generate logs: {str(e)}")
        return False
    
    # Test 3: Check log files exist
    print("3. Checking log files...")
    log_files = [
        "privacy_audit_log.jsonl",
        "privacy_incidents.log", 
        "ai_proxy_requests.jsonl"
    ]
    
    for log_file in log_files:
        if os.path.exists(log_file):
            print(f"   ✅ {log_file} exists")
        else:
            print(f"   ⚠️  {log_file} not found (will be created when needed)")
    
    # Test 4: Load and parse audit logs
    print("4. Testing audit log parsing...")
    try:
        logs = []
        with open("privacy_audit_log.jsonl", 'r', encoding='utf-8') as f:
            for line in f:
                if line.strip():
                    logs.append(json.loads(line))
        
        print(f"   ✅ Loaded {len(logs)} audit log entries")
        
        # Test metrics extraction
        entities_by_type = {}
        for log in logs:
            entities = log.get('entities', [])
            for entity in entities:
                entity_type = entity.get('type', 'unknown')
                entities_by_type[entity_type] = entities_by_type.get(entity_type, 0) + 1
        
        print(f"   ✅ Entity types found: {list(entities_by_type.keys())}")
        
    except Exception as e:
        print(f"   ❌ Failed to parse audit logs: {str(e)}")
        return False
    
    # Test 5: Test CrewAI simulation
    print("5. Testing CrewAI simulation...")
    try:
        from test_crewai_simulation import test_privacy_with_crewai_simulation
        
        # Run a quick simulation
        result = test_privacy_with_crewai_simulation()
        
        if result['status'] == 'completed':
            print(f"   ✅ CrewAI simulation working - Decision: {result['decision']}")
        else:
            print(f"   ⚠️  CrewAI simulation issues: {result.get('status', 'unknown')}")
            
    except Exception as e:
        print(f"   ❌ CrewAI simulation failed: {str(e)}")
        return False
    
    print("\n🎉 All dashboard data sources working!")
    print("📊 Dashboard ready for Streamlit")
    return True


def generate_dashboard_preview():
    """Generate a text preview of dashboard metrics"""
    print("\n📊 Dashboard Metrics Preview")
    print("=" * 50)
    
    try:
        # Load audit logs
        logs = []
        with open("privacy_audit_log.jsonl", 'r', encoding='utf-8') as f:
            for line in f:
                if line.strip():
                    logs.append(json.loads(line))
        
        # Calculate metrics
        entities_by_type = {}
        modes_by_count = {}
        total_entities = 0
        
        for log in logs:
            mode = log.get('mode', 'unknown')
            modes_by_count[mode] = modes_by_count.get(mode, 0) + 1
            
            entities = log.get('entities', [])
            total_entities += len(entities)
            
            for entity in entities:
                entity_type = entity.get('type', 'unknown')
                entities_by_type[entity_type] = entities_by_type.get(entity_type, 0) + 1
        
        print(f"📈 Total Requests: {len(logs)}")
        print(f"🔍 Total Entities: {total_entities}")
        print(f"📊 Avg Entities/Request: {total_entities/len(logs):.1f}")
        print(f"🎯 Entity Types: {len(entities_by_type)}")
        
        print("\n📊 Entity Distribution:")
        for entity_type, count in sorted(entities_by_type.items()):
            print(f"   {entity_type}: {count}")
        
        print(f"\n🔧 Mode Distribution:")
        for mode, count in sorted(modes_by_count.items()):
            print(f"   {mode}: {count}")
        
        # Show sample entries
        print(f"\n📋 Recent Activity (last 3 entries):")
        for i, log in enumerate(logs[-3:], 1):
            print(f"\n   Entry {i}:")
            print(f"   Timestamp: {log.get('timestamp', '')[:19]}")
            print(f"   Mode: {log.get('mode', '')}")
            print(f"   Entities: {len(log.get('entities', []))}")
            print(f"   Original: {log.get('original_text', '')[:50]}...")
            print(f"   Redacted: {log.get('redacted_text', '')[:50]}...")
        
    except Exception as e:
        print(f"❌ Failed to generate preview: {str(e)}")


if __name__ == "__main__":
    success = test_dashboard_data_sources()
    
    if success:
        generate_dashboard_preview()
        
        print(f"\n🚀 Ready to run Streamlit!")
        print(f"   Command: streamlit run dashboard.py")
        print(f"   URL: http://localhost:8501")
    else:
        print(f"\n❌ Dashboard not ready - fix issues first")
