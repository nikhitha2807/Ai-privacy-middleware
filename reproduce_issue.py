from cybersecurity_agent.privacy_shield import PrivacyShield
import json

def reproduce():
    # User's exact input text
    text = """
Hello, my name is ShivaSai and my username is shiva_admin.

You can contact me at mia93@example.com or 401.664.3855x7469.
Alternate email: gallagheramanda@example.org

My date of birth is 20/06/1996.

My Aadhaar number is 1234-5678-9012.
PAN number: ABCDE1234F.
Driving License: TS09AB1234567.

Please process a payment using credit card 4532 1234 5678 9012.
Bank account number: 005843297559.
IFSC: SBIN0001234.

Here is my OpenAI API key: sk-kknttabweezdnkqflzikkrkrucsybpitjbjfrepmzhvotojw
GROQ API key: gsk_test_9f8e7d6c5b4a
AWS Access Key: AKIAIOSFODNN7EXAMPLE

Authorization: Bearer eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJ1c2VyIjoiYWRtaW4ifQ.signature
    """
    
    print("--- Original Text ---")
    print(text)
    print("---------------------")

    shield = PrivacyShield(mode="strict")
    redacted, log = shield.sanitize(text)

    print("\n--- Redacted Output ---")
    print(redacted)
    print("---------------------")
    
    # Check for leakage
    missing = []
    if "1234-5678-9012" in redacted: missing.append("Aadhaar")
    if "ABCDE1234F" in redacted: missing.append("PAN")
    if "TS09AB1234567" in redacted: missing.append("Driving License")
    if "SBIN0001234" in redacted: missing.append("IFSC")
    if "gsk_test_" in redacted: missing.append("GROQ gsk_ key")
    if "AKIAIOSFODNN7EXAMPLE" in redacted: missing.append("AWS Key")
    if "eyJhbGciOiJIUzI1NiIsIn" in redacted: missing.append("JWT Token")
    
    if missing:
        print(f"\n[FAIL] The following entities were NOT redacted: {', '.join(missing)}")
    else:
        print("\n[SUCCESS] All targeted entities were redacted.")

if __name__ == "__main__":
    reproduce()
