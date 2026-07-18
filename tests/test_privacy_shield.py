from hackkk.tools.privacy_shield import PrivacyShield


if __name__ == "__main__":
    shield = PrivacyShield(
    mode="strict",
    entities=["EMAIL", "PHONE", "CREDIT_CARD", "TOKEN", "ACCOUNT_ID"],
    )
    text = "Email john@example.com, key sk-abc123"
    redacted, log_entry = shield.sanitize(text)
    

    print("Redacted:", redacted)
    print("Log entry:", log_entry)


