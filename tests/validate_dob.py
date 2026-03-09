from datetime import date, datetime
import sys

# Assume we can import PrivacyShield from the module
try:
    from cybersecurity_agent.privacy_shield import PrivacyShield
except ImportError:
    # Add src to path if needed for running as script
    sys.path.append("c:\\Users\\nikhi\\cybersecurity_agent\\src")
    from cybersecurity_agent.privacy_shield import PrivacyShield

def test_dob_generation_format_and_range():
    print("Starting validation...")
    shield = PrivacyShield(mode="synthetic")
    
    failures = []
    
    # Generate multiple samples to ensure range consistency
    for i in range(50):
        # We need to target a text that gets recognized as a DOB.
        # original value doesn't matter much for synthetic replacement, 
        # but needs to be detected.
        # The default recognizer looks for MM/DD/YYYY or DD/MM/YYYY
        original_text = "My DOB is 01/01/1980" 
        
        # PrivacyShield.sanitize returns (redacted_text, log)
        redacted, log = shield.sanitize(original_text)
        
        # Extracted redacted part (simple parse or check log)
        # "My DOB is " length is 10
        generated_dob = redacted[10:]
        
        # Check format DD/MM/YYYY
        try:
            dob_date = datetime.strptime(generated_dob, "%d/%m/%Y").date()
        except ValueError:
            msg = f"Generated DOB '{generated_dob}' does not match format DD/MM/YYYY"
            print(f"FAIL: {msg}")
            failures.append(msg)
            continue
            
        # Check Age Range (18 to 80)
        today = date.today()
        # Calculate age correctly accounting for month/day
        age = today.year - dob_date.year - ((today.month, today.day) < (dob_date.month, dob_date.day))
        
        if not (18 <= age <= 80):
            msg = f"Generated DOB {generated_dob} results in age {age}, which is out of range 18-80"
            print(f"FAIL: {msg}")
            failures.append(msg)

    if failures:
        print(f"\nValidation FAILED with {len(failures)} errors.")
        sys.exit(1)
    else:
        print("\nAll 50 generated DOBs passed validation checks for format and age range.")

if __name__ == "__main__":
    test_dob_generation_format_and_range()
