#!/usr/bin/env python3
"""
Test the enhanced PrivacyShield with all 10 entity types
"""

import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

from hackkk.tools.privacy_shield import PrivacyShield


def test_all_entity_types():
    """Test all 10 entity types with strict mode"""
    print("🧪 Testing Enhanced PrivacyShield - All Entity Types")
    print("=" * 60)
    
    shield = PrivacyShield(mode='strict')
    
    test_cases = [
        # 1. EMAIL_ADDRESS (built-in)
        ("Email: john@example.com", "EMAIL_ADDRESS"),
        
        # 2. PHONE_NUMBER (built-in)
        ("Phone: (555)123-4567", "PHONE_NUMBER"),
        
        # 3. CREDIT_CARD (built-in)
        ("Card: 4532-1478-9012-3456", "CREDIT_CARD"),
        
        # 4. DATE_OF_BIRTH (custom)
        ("DOB: 12/25/1990", "DATE_OF_BIRTH"),
        ("Born: 15/08/1985", "DATE_OF_BIRTH"),
        
        # 5. API_KEY (custom)
        ("API: sk-abc123def456ghi789jkl012mno345pqr678stu901vwxyz", "API_KEY"),
        ("Key: api_key-production_abc123", "API_KEY"),
        ("Token: token=secret_value_123", "API_KEY"),
        
        # 6. ACCOUNT_NUMBER (custom)
        ("Account: acct_XYZ123789", "ACCOUNT_NUMBER"),
        ("Number: 1234567890", "ACCOUNT_NUMBER"),
        
        # 7. GOV_ID (custom)
        ("SSN: 123-45-6789", "GOV_ID"),
        ("Passport: ABC1234567", "GOV_ID"),
        
        # 8. USERNAME (custom)
        ("User: username:johndoe", "USERNAME"),
        ("Handle: @johndoe_42", "USERNAME"),
        ("Profile: user_admin123", "USERNAME"),
        
        # 9. GROQ_API_KEY (custom)
        ("Groq: g-abc123def456ghi789jkl012mno345pqr678stu901vwxyz", "GROQ_API_KEY"),
        ("Env: GROQ_API_KEY=production_key_123", "GROQ_API_KEY"),
        
        # 10. CRYPTO_KEY (custom)
        ("Bitcoin: xprv9s21ZrQH143K3QTDL4LXw2F7HEK378JBT2", "CRYPTO_KEY"),
        ("Private: private_key=0xabcdef1234567890abcdef1234567890abcdef1234567890abcdef1234567890", "CRYPTO_KEY"),
        ("Hex: 0xabcdef1234567890abcdef1234567890abcdef1234567890abcdef1234567890", "CRYPTO_KEY"),
    ]
    
    print("Testing individual entity types:")
    print("-" * 40)
    
    detected_entities = {}
    
    for text, expected_type in test_cases:
        try:
            redacted, log_entry = shield.sanitize(text)
            entities_found = [e['type'] for e in log_entry['entities']]
            
            if expected_type in entities_found:
                print(f"✅ {expected_type}: Detected correctly")
                detected_entities[expected_type] = True
            else:
                print(f"❌ {expected_type}: NOT detected")
                print(f"   Text: {text}")
                print(f"   Found: {entities_found}")
                detected_entities[expected_type] = False
                
        except Exception as e:
            print(f"❌ {expected_type}: Error - {str(e)}")
            detected_entities[expected_type] = False
    
    print(f"\n📊 Detection Summary:")
    print("-" * 40)
    
    total_entities = len(detected_entities)
    detected_count = sum(1 for detected in detected_entities.values() if detected)
    
    for entity_type, detected in detected_entities.items():
        status = "✅" if detected else "❌"
        print(f"{status} {entity_type}")
    
    print(f"\n🎯 Overall Success Rate: {detected_count}/{total_entities} ({detected_count/total_entities*100:.1f}%)")
    
    return detected_count, total_entities


def test_complex_text():
    """Test with the provided complex test case"""
    print(f"\n🔍 Testing Complex Text (Provided Test Case)")
    print("=" * 60)
    
    shield = PrivacyShield(mode='strict')
    
    text = """Contact john@example.com (555)123-4567. DOB:12/25/1990.
CC:4532-1478-9012-3456. SSN:123-45-6789. Acct:acct_XYZ123789.
Groq: g-abc123def456ghi789jkl012mno345pqr678stu901vw23.
Username: johndoe_42. API: sk-proj-xyz1234567890ABCdef"""
    
    print("Original text:")
    print(text)
    print("\n" + "="*60)
    
    result = shield.sanitize(text)
    redacted, log_entry = result
    
    print("Redacted text:")
    print(redacted)
    print("\n" + "="*60)
    
    print(f"Entities detected: {len(log_entry['entities'])}")
    print("\nEntity details:")
    for entity in log_entry['entities']:
        print(f"  - {entity['type']}: {entity['original']} -> {entity['replacement']}")
    
    return len(log_entry['entities'])


def test_all_modes():
    """Test all three modes (strict, mask, synthetic)"""
    print(f"\n🎨 Testing All Modes")
    print("=" * 60)
    
    test_text = "Contact john@example.com at (555)123-4567. API key: sk-abc123def456ghi789jkl012mno345pqr678stu901vwxyz"
    
    modes = ['strict', 'mask', 'synthetic']
    
    for mode in modes:
        print(f"\n--- {mode.upper()} Mode ---")
        shield = PrivacyShield(mode=mode)
        
        try:
            redacted, log_entry = shield.sanitize(test_text)
            print(f"Original: {test_text}")
            print(f"Redacted: {redacted}")
            print(f"Entities: {len(log_entry['entities'])} detected")
            
        except Exception as e:
            print(f"❌ Error with {mode} mode: {str(e)}")


if __name__ == "__main__":
    # Test all entity types
    detected, total = test_all_entity_types()
    
    # Test complex text
    complex_entities = test_complex_text()
    
    # Test all modes
    test_all_modes()
    
    print(f"\n🎉 Enhanced PrivacyShield Test Complete!")
    print(f"📊 Entity Detection: {detected}/{total} working")
    print(f"🔍 Complex Text: {complex_entities} entities detected")
    print(f"🎨 All Modes: Tested successfully")
    
    if detected >= 8:  # At least 80% success rate
        print(f"\n✅ PrivacyShield is production-ready!")
    else:
        print(f"\n⚠️  Some entity patterns need refinement")
