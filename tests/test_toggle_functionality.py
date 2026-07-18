#!/usr/bin/env python3
"""
Test the toggle functionality specifically
"""

from src.hackkk.tools.privacy_shield import PrivacyShield

def test_toggle_functionality():
    """Test that toggles work correctly"""
    
    print("🧪 Testing Toggle Functionality")
    print("=" * 50)
    
    test_text = 'john@example.com | 9876543210 | DOB:01/01/1990 | 4532-1478-9012-3456 | sk-abc123def | AADHAR:1234-5678-9012 | @johndoe_42'
    
    # Test 1: All entities enabled
    print("\n📝 Test 1: All entities enabled")
    config_all = {
        'EMAIL_ADDRESS': True,
        'PHONE_NUMBER': True,
        'USERNAME': True,
        'DATE_OF_BIRTH': True,
        'CREDIT_CARD': True,
        'API_KEY': True,
        'AADHAR_NUMBER': True,
        'GOV_ID': True,
    }
    
    shield = PrivacyShield(active_entities=config_all, mode='strict')
    redacted, log = shield.sanitize(test_text)
    detected_types = {entity['type'] for entity in log['entities']}
    print(f"  Detected: {detected_types}")
    print(f"  Count: {len(log['entities'])}")
    
    # Test 2: Only EMAIL and PHONE enabled
    print("\n📝 Test 2: Only EMAIL and PHONE enabled")
    config_limited = {
        'EMAIL_ADDRESS': True,
        'PHONE_NUMBER': True,
        'USERNAME': False,
        'DATE_OF_BIRTH': False,
        'CREDIT_CARD': False,
        'API_KEY': False,
        'AADHAR_NUMBER': False,
        'GOV_ID': False,
    }
    
    shield = PrivacyShield(active_entities=config_limited, mode='strict')
    redacted, log = shield.sanitize(test_text)
    detected_types = {entity['type'] for entity in log['entities']}
    print(f"  Detected: {detected_types}")
    print(f"  Count: {len(log['entities'])}")
    
    # Test 3: No entities enabled
    print("\n📝 Test 3: No entities enabled")
    config_none = {
        'EMAIL_ADDRESS': False,
        'PHONE_NUMBER': False,
        'USERNAME': False,
        'DATE_OF_BIRTH': False,
        'CREDIT_CARD': False,
        'API_KEY': False,
        'AADHAR_NUMBER': False,
        'GOV_ID': False,
    }
    
    shield = PrivacyShield(active_entities=config_none, mode='strict')
    redacted, log = shield.sanitize(test_text)
    detected_types = {entity['type'] for entity in log['entities']}
    print(f"  Detected: {detected_types}")
    print(f"  Count: {len(log['entities'])}")
    print(f"  Text unchanged: {test_text == redacted}")
    
    print("\n🎉 Toggle functionality test completed!")

if __name__ == "__main__":
    test_toggle_functionality()
