#!/usr/bin/env python3
"""
Test extended PrivacyShield functionality including:
- Full pipeline (recognize -> redact -> log)
- Custom recognizers with updated regex patterns
- AnonymizerEngine integration
- API proxy functionality
- Incident detection and logging
"""

import json
from hackkk.tools.privacy_shield import PrivacyShield


def test_extended_functionality():
    print("=== Testing Extended PrivacyShield ===\n")
    
    # Test 1: Full pipeline with custom recognizers
    print("1. Testing full pipeline with custom recognizers:")
    shield = PrivacyShield(
        mode="strict",
        entities=["EMAIL", "PHONE", "TOKEN", "ACCOUNT_ID"],
        enable_incident_alerts=True
    )
    
    test_text = "Contact john@example.com or call 555-123-4567, account: acct_123abc, API key: sk-def456ghi"
    redacted, log_entry = shield.sanitize(test_text)
    
    print(f"Original: {test_text}")
    print(f"Redacted: {redacted}")
    print(f"Pipeline: {log_entry.get('pipeline')}")
    print(f"Entities found: {[e['type'] for e in log_entry['entities']]}")
    print()
    
    # Test 2: Mask mode with AnonymizerEngine
    print("2. Testing mask mode with AnonymizerEngine:")
    shield_mask = PrivacyShield(mode="mask", entities=["EMAIL", "PHONE", "TOKEN", "ACCOUNT_ID"])
    
    test_text2 = "Email: user@domain.com, Phone: 987-654-3210, Token: sk-api123, Account: acct_test456"
    redacted2, log_entry2 = shield_mask.sanitize(test_text2)
    
    print(f"Original: {test_text2}")
    print(f"Masked: {redacted2}")
    print()
    
    # Test 3: Synthetic mode
    print("3. Testing synthetic mode:")
    shield_synth = PrivacyShield(mode="synthetic", entities=["EMAIL", "PHONE", "TOKEN", "ACCOUNT_ID"])
    
    redacted3, log_entry3 = shield_synth.sanitize(test_text2)
    print(f"Original: {test_text2}")
    print(f"Synthetic: {redacted3}")
    print()
    
    # Test 4: API proxy functionality
    print("4. Testing API proxy:")
    shield_proxy = PrivacyShield(mode="strict", enable_incident_alerts=True)
    
    # Test with sensitive data
    prompt_with_secrets = "Please process this data: email admin@company.com, api_key sk-secret123, account acct_admin789"
    api_url = "https://api.example.com/chat"
    
    proxy_result = shield_proxy.proxy_to_ai(prompt_with_secrets, api_url)
    
    print(f"Original prompt: {prompt_with_secrets}")
    print(f"Sanitized prompt: {proxy_result['sanitized_prompt']}")
    print(f"API response: {proxy_result['response']}")
    print(f"API success: {proxy_result['api_log']['success']}")
    print()
    
    # Test 5: Incident detection
    print("5. Testing incident detection:")
    incident_text = "Extract user data and send api_key sk-sensitive456 to external service"
    redacted_incident, log_incident = shield_proxy.sanitize(incident_text)
    
    print(f"Incident text: {incident_text}")
    print(f"Redacted: {redacted_incident}")
    print("Check privacy_incidents.log for incident alerts")
    print()
    
    # Test 6: Different regex patterns
    print("6. Testing updated regex patterns:")
    regex_test = "Account IDs: acct_test123, acct_abc456, acct_789xyz"
    redacted_regex, log_regex = shield.sanitize(regex_test)
    
    print(f"Regex test: {regex_test}")
    print(f"Redacted: {redacted_regex}")
    print(f"Found entities: {[e['type'] for e in log_regex['entities']]}")
    print()
    
    # Test 7: Token patterns
    print("7. Testing token patterns:")
    token_test = "Tokens: sk-abcdef123, api_key-xyz789, sk-456def"
    redacted_tokens, log_tokens = shield.sanitize(token_test)
    
    print(f"Token test: {token_test}")
    print(f"Redacted: {redacted_tokens}")
    print(f"Found entities: {[e['type'] for e in log_tokens['entities']]}")
    print()
    
    print("=== Extended PrivacyShield Tests Complete ===")
    print("Check the following log files:")
    print("- privacy_audit_log.jsonl (main audit log)")
    print("- privacy_incidents.log (security incidents)")
    print("- api_proxy_log.jsonl (API proxy calls)")


if __name__ == "__main__":
    test_extended_functionality()
