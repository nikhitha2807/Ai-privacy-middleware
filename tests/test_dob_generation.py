from datetime import date, datetime
import pytest
from cybersecurity_agent.privacy_shield import PrivacyShield

def test_dob_generation_format_and_range():
    shield = PrivacyShield(mode="synthetic")
    
    # Generate multiple samples to ensure range consistency
    for _ in range(50):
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
            pytest.fail(f"Generated DOB '{generated_dob}' does not match format DD/MM/YYYY")
            
        # Check Age Range (18 to 80)
        today = date.today()
        age = today.year - dob_date.year - ((today.month, today.day) < (dob_date.month, dob_date.day))
        
        assert 18 <= age <= 80, f"Generated DOB {generated_dob} results in age {age}, which is out of range 18-80"

if __name__ == "__main__":
    pytest.main([__file__])
