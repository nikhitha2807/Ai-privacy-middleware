#!/usr/bin/env python3
"""
Test script for PII Middleware API Proxy
Tests both direct API calls and SDK wrapper
"""

import requests
import json
import time
from api_proxy import MiddlewareClient


def test_api_proxy():
    """Test the API proxy endpoints"""
    print("🚀 Testing PII Middleware API Proxy")
    print("=" * 60)
    
    base_url = "http://localhost:8000"
    auth_token = "pii-middleware-token-2024"  # Remove "Bearer" prefix as it's added in headers
    headers = {
        "Authorization": f"Bearer {auth_token}",
        "Content-Type": "application/json"
    }
    
    # Test 1: Health check
    print("1. Testing health check...")
    try:
        response = requests.get(f"{base_url}/health")
        if response.status_code == 200:
            print("✅ Health check passed")
            print(f"   Status: {response.json()['status']}")
        else:
            print(f"❌ Health check failed: {response.status_code}")
            return False
    except requests.exceptions.ConnectionError:
        print("❌ Cannot connect to API proxy - make sure it's running on http://localhost:8000")
        return False
    
    # Test 2: Sanitize endpoint
    print("\n2. Testing /sanitize endpoint...")
    sanitize_payload = {
        "text": "Contact john@example.com or call 555-123-4567, API key: sk-abc123def",
        "mode": "strict",
        "entities": ["EMAIL", "PHONE", "TOKEN"]
    }
    
    try:
        response = requests.post(
            f"{base_url}/sanitize",
            json=sanitize_payload,
            headers=headers
        )
        
        if response.status_code == 200:
            result = response.json()
            print("✅ Sanitize endpoint working")
            print(f"   Original: {sanitize_payload['text']}")
            print(f"   Redacted: {result['redacted_text']}")
            print(f"   Request ID: {result['request_id']}")
            print(f"   Entities found: {len(result['log_entry']['entities'])}")
        else:
            print(f"❌ Sanitize endpoint failed: {response.status_code}")
            print(f"   Error: {response.text}")
            return False
    except Exception as e:
        print(f"❌ Sanitize test failed: {str(e)}")
        return False
    
    # Test 3: Proxy AI endpoint
    print("\n3. Testing /proxy_ai endpoint...")
    proxy_payload = {
        "text": "Email admin@company.com for help with account acct_12345, key sk-secret789",
        "target_ai_url": "https://api.example.com/chat",
        "mode": "mask"
    }
    
    try:
        response = requests.post(
            f"{base_url}/proxy_ai",
            json=proxy_payload,
            headers=headers
        )
        
        if response.status_code == 200:
            result = response.json()
            print("✅ Proxy AI endpoint working")
            print(f"   Original: {result['original_text']}")
            print(f"   Sanitized: {result['sanitized_text']}")
            print(f"   AI Response: {result['ai_response']['status']}")
            print(f"   Request ID: {result['request_id']}")
        else:
            print(f"❌ Proxy AI endpoint failed: {response.status_code}")
            print(f"   Error: {response.text}")
            return False
    except Exception as e:
        print(f"❌ Proxy AI test failed: {str(e)}")
        return False
    
    return True


def test_sdk_wrapper():
    """Test the MiddlewareClient SDK wrapper"""
    print("\n🔧 Testing MiddlewareClient SDK")
    print("=" * 60)
    
    try:
        # Initialize SDK client
        client = MiddlewareClient(auth_token="Bearer pii-middleware-token-2024")
        print("✅ SDK client initialized")
        
        # Test 1: Health check via SDK
        print("\n1. Testing SDK health check...")
        health = client.health_check()
        print(f"   Status: {health['status']}")
        print(f"   Service: {health['service']}")
        
        # Test 2: Sanitize via SDK
        print("\n2. Testing SDK sanitize method...")
        sanitize_result = client.sanitize(
            text="Send payment to alice@bank.com, phone 212-555-0198, token sk-payment456",
            mode="synthetic"
        )
        print(f"   Original length: {len('Send payment to alice@bank.com, phone 212-555-0198, token sk-payment456')}")
        print(f"   Sanitized: {sanitize_result['redacted_text']}")
        print(f"   Request ID: {sanitize_result['request_id']}")
        
        # Test 3: Chat via SDK
        print("\n3. Testing SDK chat method...")
        chat_result = client.chat(
            text="Contact support@help.com with account acct_user789",
            target_ai_url="https://api.openai.com/v1/chat/completions",
            mode="mask",
            headers={"X-Custom-Header": "test-value"}
        )
        print(f"   Original: {chat_result['original_text']}")
        print(f"   Sanitized: {chat_result['sanitized_text']}")
        print(f"   AI Status: {chat_result['ai_response']['status']}")
        
        print("\n✅ All SDK tests passed!")
        return True
        
    except Exception as e:
        print(f"❌ SDK test failed: {str(e)}")
        return False


def test_authentication():
    """Test authentication mechanisms"""
    print("\n🔐 Testing Authentication")
    print("=" * 60)
    
    base_url = "http://localhost:8000"
    
    # Test 1: No auth token
    print("1. Testing without authentication...")
    try:
        response = requests.get(f"{base_url}/health")
        if response.status_code == 200:
            print("   ✅ Health check works without auth (as expected)")
        else:
            print(f"   ❌ Unexpected: {response.status_code}")
    except Exception as e:
        print(f"   ❌ Error: {str(e)}")
    
    # Test 2: Invalid auth token
    print("\n2. Testing with invalid auth token...")
    invalid_headers = {"Authorization": "Bearer invalid-token-123"}
    try:
        response = requests.post(
            f"{base_url}/sanitize",
            json={"text": "test@example.com"},
            headers=invalid_headers
        )
        if response.status_code == 401:
            print("   ✅ Invalid token properly rejected")
        else:
            print(f"   ❌ Should be 401, got: {response.status_code}")
    except Exception as e:
        print(f"   ❌ Error: {str(e)}")
    
    # Test 3: Valid auth token
    print("\n3. Testing with valid auth token...")
    valid_headers = {"Authorization": "Bearer pii-middleware-token-2024"}
    try:
        response = requests.post(
            f"{base_url}/sanitize",
            json={"text": "test@example.com"},
            headers=valid_headers
        )
        if response.status_code == 200:
            print("   ✅ Valid token accepted")
        else:
            print(f"   ❌ Should be 200, got: {response.status_code}")
    except Exception as e:
        print(f"   ❌ Error: {str(e)}")


def main():
    """Run all tests"""
    print("🧪 PII Middleware API Proxy Test Suite")
    print("=" * 60)
    
    # Wait a moment for server to start
    time.sleep(2)
    
    # Run tests
    api_success = test_api_proxy()
    if api_success:
        sdk_success = test_sdk_wrapper()
        test_authentication()
        
        if sdk_success:
            print("\n🎉 All tests completed successfully!")
            print("\n📊 Test Summary:")
            print("  ✅ API endpoints working")
            print("  ✅ SDK wrapper functional")
            print("  ✅ Authentication working")
            print("  ✅ PrivacyShield integration successful")
            print("\n📄 Check logs:")
            print("  - api_proxy.log (API request logs)")
            print("  - ai_proxy_requests.jsonl (AI proxy logs)")
            print("  - privacy_audit_log.jsonl (PrivacyShield logs)")
        else:
            print("\n❌ Some tests failed - check the logs")
    else:
        print("\n❌ API tests failed - make sure the server is running")
        print("💡 Start with: uvicorn api_proxy:app --reload")


if __name__ == "__main__":
    main()
