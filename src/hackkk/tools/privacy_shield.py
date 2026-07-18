import json
import logging
import re
from datetime import datetime
from typing import Dict, List, Tuple, Optional

from faker import Faker
from presidio_analyzer import AnalyzerEngine, Pattern, PatternRecognizer, RecognizerResult
from presidio_anonymizer import AnonymizerEngine, OperatorConfig


class PrivacyShield:
    """
    Enhanced PrivacyShield: Comprehensive PII/secrets detection using Microsoft Presidio.
    
    Detects 10 entity types:
    1. EMAIL_ADDRESS (built-in)
    2. PHONE_NUMBER (built-in) 
    3. CREDIT_CARD (built-in)
    4. DATE_OF_BIRTH - MM/DD/YYYY or DD/MM/YYYY
    5. API_KEY - sk-[a-z0-9]{48}, api_key-*, token=*
    6. ACCOUNT_NUMBER - acct_[a-z0-9]{8,20}, \d{10,12}
    7. GOV_ID - SSN: \d{3}-\d{2}-\d{4}, Passport: [A-Z]{3}\d{7}
    8. USERNAME - username:*, @handle, user_*
    9. GROQ_API_KEY - g-[a-z0-9]{40,60}, GROQ_API_KEY=*
    10. CRYPTO_KEY - xprv*, private_key=*, 0x[a-f0-9]{64}

    Modes:
      - strict:     Replace with "[ENTITY_TYPE]"
      - mask:       Mask values (e.g., john@.com, 555--4567)
      - synthetic:  Replace with fake values using Faker
    """

    def __init__(
        self,
        mode: str = "mask",
        entities: List[str] = None,
        log_file: str = "privacy_audit_log.jsonl",
        enable_incident_alerts: bool = True,
        active_entities: Dict[str, bool] = None,
    ) -> None:
        if mode not in {"strict", "mask", "synthetic"}:
            raise ValueError("mode must be one of: 'strict', 'mask', 'synthetic'")
        
        self.mode = mode
        self.log_file = log_file
        self.enable_incident_alerts = enable_incident_alerts
        
        # New: active_entities dict for toggles
        if active_entities is not None:
            self.active_entities = active_entities
        else:
            # If entities list is provided, activate those. Otherwise default.
            if entities:
                self.active_entities = {ent: True for ent in entities}
            else:
                # Default subset of entities to True
                self.active_entities = {
                    "EMAIL_ADDRESS": True,
                    "PHONE_NUMBER": True,
                    "USERNAME": False,
                    "DATE_OF_BIRTH": True,
                    "CREDIT_CARD": True,
                    "API_KEY": True,
                    "AADHAR_NUMBER": True,
                    "GOV_ID": False,
                    "ACCOUNT_NUMBER": True,
                    "GROQ_API_KEY": True,
                    "CRYPTO_KEY": True,
                }
        
        # Default entities to detect (legacy support)
        if entities is None:
            entities = [
                "EMAIL_ADDRESS", "PHONE_NUMBER", "CREDIT_CARD", "DATE_OF_BIRTH",
                "API_KEY", "ACCOUNT_NUMBER", "GOV_ID", "USERNAME", "GROQ_API_KEY", "CRYPTO_KEY", "AADHAR_NUMBER"
            ]
        
        self.entities = entities
        
        # Initialize components
        self.analyzer = AnalyzerEngine()
        self.anonymizer = AnonymizerEngine()
        self.faker = Faker()
        
        # Setup logging
        self.logger = logging.getLogger(__name__)
        if not self.logger.handlers:
            handler = logging.FileHandler(log_file)
            formatter = logging.Formatter('%(asctime)s - %(levelname)s - %(message)s')
            handler.setFormatter(formatter)
            self.logger.addHandler(handler)
            self.logger.setLevel(logging.INFO)
        
        # Register custom recognizers
        self._register_only_active_recognizers()
    
    def _register_only_active_recognizers(self):
        """Register only active recognizers based on active_entities dict"""
        
        # Clear existing registry to start fresh
        self.analyzer = AnalyzerEngine()
        
        # Built-in recognizers (only register if active)
        if self.active_entities.get("EMAIL_ADDRESS", True):
            # EMAIL_ADDRESS is built-in, keep it
            pass
        else:
            # Remove EMAIL_ADDRESS recognizer if disabled
            try:
                email_recognizer = self.analyzer.registry.get_recognizer("EMAIL_ADDRESS")
                if email_recognizer:
                    self.analyzer.registry.remove_recognizer(email_recognizer)
            except:
                pass
        
        if self.active_entities.get("PHONE_NUMBER", True):
            # Add custom phone number recognizer for better detection
            phone_patterns = [
                Pattern(name="mobile_10_digit", regex=r"\b\d{10}\b", score=0.9),  # High priority for 10-digit mobile
                Pattern(name="indian_mobile", regex=r"\+91-\d{10}\b", score=0.95),
                Pattern(name="phone_with_parentheses", regex=r"\(\d{3}\)\d{3}-\d{4}", score=0.85),
            ]
            phone_recognizer = PatternRecognizer(
                supported_entity="PHONE_NUMBER",
                patterns=phone_patterns,
                context=["phone", "mobile", "call", "contact"],
                supported_language="en"
            )
            self.analyzer.registry.add_recognizer(phone_recognizer)
        else:
            # Remove PHONE_NUMBER recognizer if disabled
            try:
                phone_recognizer = self.analyzer.registry.get_recognizer("PHONE_NUMBER")
                if phone_recognizer:
                    self.analyzer.registry.remove_recognizer(phone_recognizer)
            except:
                pass
        
        if self.active_entities.get("CREDIT_CARD", True):
            # CREDIT_CARD is built-in, keep it
            pass
        else:
            # Remove CREDIT_CARD recognizer if disabled
            try:
                credit_recognizer = self.analyzer.registry.get_recognizer("CREDIT_CARD")
                if credit_recognizer:
                    self.analyzer.registry.remove_recognizer(credit_recognizer)
            except:
                pass
        
        # Custom recognizers (only register if active)
        if self.active_entities.get("DATE_OF_BIRTH", False):
            dob_patterns = [
                Pattern(name="dob_mmddyyyy", regex=r"(0[1-9]|1[0-2])/(0[1-9]|[12]\d|3[01])/(19|20)\d{2}", score=0.8),
                Pattern(name="dob_ddmmyyyy", regex=r"(0[1-9]|[12]\d|3[01])/(0[1-9]|1[0-2])/(19|20)\d{2}", score=0.8),
                Pattern(name="dob_ddmmyyyy_dash", regex=r"(0[1-9]|[12]\d|3[01])-(0[1-9]|1[0-2])-(19|20)\d{2}", score=0.8),
                Pattern(name="dob_mmddyyyy_dash", regex=r"(0[1-9]|1[0-2])-(0[1-9]|[12]\d|3[01])-(19|20)\d{2}", score=0.8),
            ]
            dob_recognizer = PatternRecognizer(
                supported_entity="DATE_OF_BIRTH",
                patterns=dob_patterns,
                context=["birth", "born", "dob", "birthday"],
                supported_language="en"
            )
            self.analyzer.registry.add_recognizer(dob_recognizer)
        
        if self.active_entities.get("API_KEY", False):
            api_key_patterns = [
                Pattern(name="openai_key", regex=r"sk-[a-zA-Z0-9]{8,60}", score=0.95),  # Lowered min length
                Pattern(name="openai_proj_key", regex=r"sk-proj-[a-zA-Z0-9]{8,60}", score=0.98),  # sk-proj keys
                Pattern(name="api_key_prefix", regex=r"api_key-[a-zA-Z0-9_-]+", score=0.9),
                Pattern(name="token_equals", regex=r"token=[a-zA-Z0-9_-]+", score=0.85),
                Pattern(name="sk_key_short", regex=r"sk-[a-zA-Z0-9]{5,}", score=0.8),  # Even shorter sk- keys
            ]
            api_recognizer = PatternRecognizer(
                supported_entity="API_KEY",
                patterns=api_key_patterns,
                context=["api", "key", "token", "secret"],
                supported_language="en"
            )
            self.analyzer.registry.add_recognizer(api_recognizer)

        if self.active_entities.get("ACCOUNT_NUMBER", False):
            account_patterns = [
                Pattern(name="acct_prefix", regex=r"acct_[a-z0-9]{4,20}", score=0.9),
                Pattern(name="account_digits", regex=r"\b\d{10,12}\b", score=0.5),
                Pattern(name="account_long_digits", regex=r"\b\d{14,16}\b", score=0.8),
            ]
            account_recognizer = PatternRecognizer(
                supported_entity="ACCOUNT_NUMBER",
                patterns=account_patterns,
                context=["account", "acct", "number"],
                supported_language="en"
            )
            self.analyzer.registry.add_recognizer(account_recognizer)

        if self.active_entities.get("GROQ_API_KEY", False):
            groq_patterns = [
                Pattern(name="groq_key", regex=r"g-[a-z0-9]{20,60}", score=0.95),
                Pattern(name="groq_env", regex=r"GROQ_API_KEY=[a-zA-Z0-9_-]+", score=0.9),
            ]
            groq_recognizer = PatternRecognizer(
                supported_entity="GROQ_API_KEY",
                patterns=groq_patterns,
                context=["groq", "api", "key"],
                supported_language="en"
            )
            self.analyzer.registry.add_recognizer(groq_recognizer)

        if self.active_entities.get("CRYPTO_KEY", False):
            crypto_patterns = [
                Pattern(name="xprv_key", regex=r"xprv[a-zA-Z0-9_-]+", score=0.95),
                Pattern(name="private_key_equals", regex=r"private_key=[a-fA-F0-9_-]+", score=0.9),
                Pattern(name="hex_private", regex=r"0x[a-f0-9]{64}", score=0.85),
            ]
            crypto_recognizer = PatternRecognizer(
                supported_entity="CRYPTO_KEY",
                patterns=crypto_patterns,
                context=["crypto", "bitcoin", "ethereum", "private", "key", "wallet"],
                supported_language="en"
            )
            self.analyzer.registry.add_recognizer(crypto_recognizer)
        
        if self.active_entities.get("AADHAR_NUMBER", False):
            aadhar_patterns = [
                Pattern(name="aadhar_12_digit", regex=r"\b\d{12}\b", score=0.9),
                Pattern(name="aadhar_with_spaces", regex=r"\b\d{4}\s\d{4}\s\d{4}\b", score=0.9),
                Pattern(name="aadhar_with_dashes", regex=r"\b\d{4}-\d{4}-\d{4}\b", score=0.98),  # Higher score than account
            ]
            aadhar_recognizer = PatternRecognizer(
                supported_entity="AADHAR_NUMBER",
                patterns=aadhar_patterns,
                context=["aadhar", "uid", "identity", "india"],
                supported_language="en"
            )
            self.analyzer.registry.add_recognizer(aadhar_recognizer)
        
        if self.active_entities.get("USERNAME", False):
            username_patterns = [
                Pattern(name="username_prefix", regex=r"username:[a-zA-Z0-9_-]+", score=0.85),
                Pattern(name="handle_pattern", regex=r"@[a-zA-Z0-9_-]+", score=0.8),
                Pattern(name="user_prefix", regex=r"user_[a-zA-Z0-9_-]+", score=0.75),
                Pattern(name="username_pattern", regex=r"\b[a-zA-Z]+_\d{2,}\b", score=0.7),  # johndoe_42
                Pattern(name="simple_username", regex=r"\b[a-zA-Z]{3,}\d{2,}\b", score=0.6),  # simple usernames with numbers
            ]
            username_recognizer = PatternRecognizer(
                supported_entity="USERNAME",
                patterns=username_patterns,
                context=["user", "username", "handle"],
                supported_language="en"
            )
            self.analyzer.registry.add_recognizer(username_recognizer)
        
        if self.active_entities.get("GOV_ID", False):
            gov_id_patterns = [
                Pattern(name="ssn_pattern", regex=r"\b\d{3}-\d{2}-\d{4}\b", score=0.95),
                Pattern(name="passport_pattern", regex=r"\b[A-Z]{3}\d{7}\b", score=0.9),
            ]
            gov_recognizer = PatternRecognizer(
                supported_entity="GOV_ID",
                patterns=gov_id_patterns,
                context=["ssn", "social", "security", "passport", "government"],
                supported_language="en"
            )
            self.analyzer.registry.add_recognizer(gov_recognizer)
    
    def _register_custom_recognizers(self):
        """Register custom pattern recognizers for new entity types"""
        
        # DATE_OF_BIRTH patterns
        dob_patterns = [
            Pattern(name="dob_mmddyyyy", regex=r"(0[1-9]|1[0-2])/(0[1-9]|[12]\d|3[01])/(19|20)\d{2}", score=0.8),
            Pattern(name="dob_ddmmyyyy", regex=r"(0[1-9]|[12]\d|3[01])/(0[1-9]|1[0-2])/(19|20)\d{2}", score=0.8),
            Pattern(name="dob_ddmmyyyy_dash", regex=r"(0[1-9]|[12]\d|3[01])-(0[1-9]|1[0-2])-(19|20)\d{2}", score=0.8),
            Pattern(name="dob_mmddyyyy_dash", regex=r"(0[1-9]|1[0-2])-(0[1-9]|[12]\d|3[01])-(19|20)\d{2}", score=0.8),
        ]
        dob_recognizer = PatternRecognizer(
            supported_entity="DATE_OF_BIRTH",
            patterns=dob_patterns,
            context=["birth", "born", "dob", "birthday"],
            supported_language="en"
        )
        self.analyzer.registry.add_recognizer(dob_recognizer)
        
        # API_KEY patterns
        api_key_patterns = [
            Pattern(name="openai_key", regex=r"sk-[a-zA-Z0-9]{20,60}", score=0.95),  # More flexible length
            Pattern(name="openai_proj_key", regex=r"sk-proj-[a-zA-Z0-9]{20,60}", score=0.98),  # sk-proj keys
            Pattern(name="api_key_prefix", regex=r"api_key-[a-zA-Z0-9_-]+", score=0.9),
            Pattern(name="token_equals", regex=r"token=[a-zA-Z0-9_-]+", score=0.85),
            Pattern(name="sk_key_short", regex=r"sk-[a-zA-Z0-9]{10,}", score=0.8),  # Shorter sk- keys
        ]
        api_recognizer = PatternRecognizer(
            supported_entity="API_KEY",
            patterns=api_key_patterns,
            context=["api", "key", "token", "secret"],
            supported_language="en"
        )
        self.analyzer.registry.add_recognizer(api_recognizer)
        
        # ACCOUNT_NUMBER patterns
        account_patterns = [
            Pattern(name="acct_prefix", regex=r"acct_[a-z0-9]{8,20}", score=0.9),
            Pattern(name="account_digits", regex=r"\b\d{10,12}\b", score=0.5),  # Lower score to avoid conflicts
            Pattern(name="account_long_digits", regex=r"\b\d{14,16}\b", score=0.8),
            Pattern(name="aadhar_pattern", regex=r"\b\d{4}-\d{4}-\d{4}\b", score=0.4),  # Much lower score
        ]
        account_recognizer = PatternRecognizer(
            supported_entity="ACCOUNT_NUMBER",
            patterns=account_patterns,
            context=["account", "acct", "number"],
            supported_language="en"
        )
        self.analyzer.registry.add_recognizer(account_recognizer)
        
        # Add custom phone number recognizer for better detection
        phone_patterns = [
            Pattern(name="mobile_10_digit", regex=r"\b\d{10}\b", score=0.9),  # High priority for 10-digit mobile
            Pattern(name="indian_mobile", regex=r"\+91-\d{10}\b", score=0.95),
            Pattern(name="phone_with_parentheses", regex=r"\(\d{3}\)\d{3}-\d{4}", score=0.85),
        ]
        phone_recognizer = PatternRecognizer(
            supported_entity="PHONE_NUMBER",
            patterns=phone_patterns,
            context=["phone", "mobile", "call", "contact"],
            supported_language="en"
        )
        self.analyzer.registry.add_recognizer(phone_recognizer)
        
        # GOV_ID patterns (SSN and Passport)
        gov_id_patterns = [
            Pattern(name="ssn_pattern", regex=r"\b\d{3}-\d{2}-\d{4}\b", score=0.95),
            Pattern(name="passport_pattern", regex=r"\b[A-Z]{3}\d{7}\b", score=0.9),
        ]
        gov_recognizer = PatternRecognizer(
            supported_entity="GOV_ID",
            patterns=gov_id_patterns,
            context=["ssn", "social", "security", "passport", "government"],
            supported_language="en"
        )
        self.analyzer.registry.add_recognizer(gov_recognizer)
        
        # AADHAR specific recognizer
        aadhar_patterns = [
            Pattern(name="aadhar_12_digit", regex=r"\b\d{12}\b", score=0.9),
            Pattern(name="aadhar_with_spaces", regex=r"\b\d{4}\s\d{4}\s\d{4}\b", score=0.9),
            Pattern(name="aadhar_with_dashes", regex=r"\b\d{4}-\d{4}-\d{4}\b", score=0.98),  # Higher score than account
        ]
        aadhar_recognizer = PatternRecognizer(
            supported_entity="AADHAR_NUMBER",
            patterns=aadhar_patterns,
            context=["aadhar", "uid", "identity", "india"],
            supported_language="en"
        )
        self.analyzer.registry.add_recognizer(aadhar_recognizer)
        
        # USERNAME patterns
        username_patterns = [
            Pattern(name="username_prefix", regex=r"username:[a-zA-Z0-9_-]+", score=0.85),
            Pattern(name="handle_pattern", regex=r"@[a-zA-Z0-9_-]+", score=0.8),
            Pattern(name="user_prefix", regex=r"user_[a-zA-Z0-9_-]+", score=0.75),
            Pattern(name="username_pattern", regex=r"\b[a-zA-Z]+_\d{2,}\b", score=0.7),  # johndoe_42
            Pattern(name="simple_username", regex=r"\b[a-zA-Z]{3,}\d{2,}\b", score=0.6),  # simple usernames with numbers
        ]
        username_recognizer = PatternRecognizer(
            supported_entity="USERNAME",
            patterns=username_patterns,
            context=["user", "username", "handle"],
            supported_language="en"
        )
        self.analyzer.registry.add_recognizer(username_recognizer)
        
        # GROQ_API_KEY patterns
        groq_patterns = [
            Pattern(name="groq_key", regex=r"g-[a-z0-9]{40,60}", score=0.95),
            Pattern(name="groq_env", regex=r"GROQ_API_KEY=[a-zA-Z0-9_-]+", score=0.9),
        ]
        groq_recognizer = PatternRecognizer(
            supported_entity="GROQ_API_KEY",
            patterns=groq_patterns,
            context=["groq", "api", "key"],
            supported_language="en"
        )
        self.analyzer.registry.add_recognizer(groq_recognizer)
        
        # CRYPTO_KEY patterns
        crypto_patterns = [
            Pattern(name="xprv_key", regex=r"xprv[a-zA-Z0-9_-]+", score=0.95),
            Pattern(name="private_key_equals", regex=r"private_key=[a-fA-F0-9_-]+", score=0.9),
            Pattern(name="hex_private", regex=r"0x[a-f0-9]{64}", score=0.85),
        ]
        crypto_recognizer = PatternRecognizer(
            supported_entity="CRYPTO_KEY",
            patterns=crypto_patterns,
            context=["crypto", "bitcoin", "ethereum", "private", "key", "wallet"],
            supported_language="en"
        )
        self.analyzer.registry.add_recognizer(crypto_recognizer)
    
    def sanitize(self, text: str) -> Tuple[str, Dict]:
        """
        Sanitize text containing PII/secrets.
        
        Args:
            text: Input text to sanitize
            
        Returns:
            Tuple of (redacted_text, log_entry_dict)
        """
        try:
            # Get only active entities
            active_list = [k for k, v in self.active_entities.items() if v]
            
            # Step 1: Analyze text for entities
            # Use the main analyzer but filter results afterwards
            results = self.analyzer.analyze(
                text=text,
                entities=active_list,
                language="en",
                score_threshold=0.5
            )
            
            # Filter results to only include active entities
            filtered_results = []
            for result in results:
                if result.entity_type in active_list:
                    filtered_results.append(result)
            
            # Use filtered results
            results = filtered_results
            
            # Step 2: Check for high-risk incidents
            self._check_for_incidents(results, text)
            
            # Step 3: Anonymize based on mode
            if self.mode == "strict":
                redacted_text = self._apply_strict_redaction(text, results)
            elif self.mode == "mask":
                redacted_text = self._apply_mask_redaction(text, results)
            else:  # synthetic
                redacted_text = self._apply_synthetic_redaction(text, results)
            
            # Step 4: Create log entry
            log_entry = self._create_log_entry(text, redacted_text, results)
            
            # Step 5: Write to audit log
            self._write_log_entry(log_entry)
            
            return redacted_text, log_entry
            
        except Exception as e:
            error_msg = f"Sanitization failed: {str(e)}"
            self.logger.error(error_msg)
            raise RuntimeError(error_msg)
    
    def _apply_strict_redaction(self, text: str, results: List[RecognizerResult]) -> str:
        """Apply strict redaction with [ENTITY_TYPE]"""
        operators = {}
        # Get unique entity types from results
        entity_types = {result.entity_type for result in results}
        for entity_type in entity_types:
            operators[entity_type] = OperatorConfig(
                operator_name="replace",
                params={"new_value": f"[{entity_type}]"}
            )
        
        return self.anonymizer.anonymize(
            text=text,
            analyzer_results=results,
            operators=operators
        ).text
    
    def _apply_mask_redaction(self, text: str, results: List[RecognizerResult]) -> str:
        """Apply partial masking"""
        operators = {}
        for result in results:
            original = text[result.start:result.end]
            masked_value = self._create_mask(original, result.entity_type)
            operators[str(result.start)] = OperatorConfig(
                operator_name="replace",
                params={"new_value": masked_value}
            )
        
        return self.anonymizer.anonymize(
            text=text,
            analyzer_results=results,
            operators=operators
        ).text
    
    def _apply_synthetic_redaction(self, text: str, results: List[RecognizerResult]) -> str:
        """Apply synthetic replacement with fake data"""
        operators = {}
        for result in results:
            synthetic_value = self._create_synthetic_value(result.entity_type)
            operators[str(result.start)] = OperatorConfig(
                operator_name="replace",
                params={"new_value": synthetic_value}
            )
        
        return self.anonymizer.anonymize(
            text=text,
            analyzer_results=results,
            operators=operators
        ).text
    
    def _create_mask(self, original: str, entity_type: str) -> str:
        """Create masked version of the original value"""
        if entity_type == "EMAIL_ADDRESS":
            if "@" in original:
                local, domain = original.split("@", 1)
                return f"{local[:2]}...@{domain[:3]}..."
            return "[EMAIL]"
        
        elif entity_type == "PHONE_NUMBER":
            # Keep first and last digits
            digits = re.sub(r"[^\d]", "", original)
            if len(digits) >= 4:
                return f"{digits[:2]}...{digits[-2:]}"
            return "[PHONE]"
        
        elif entity_type in ["API_KEY", "GROQ_API_KEY", "CRYPTO_KEY"]:
            # Keep first 4 and last 4 characters
            if len(original) > 8:
                return f"{original[:4]}...{original[-4:]}"
            return "[KEY]"
        
        elif entity_type == "CREDIT_CARD":
            # Keep last 4 digits
            digits = re.sub(r"[^\d]", "", original)
            if len(digits) >= 4:
                return f"****-****-****-{digits[-4:]}"
            return "[CARD]"
        
        elif entity_type == "DATE_OF_BIRTH":
            return "[DOB]"
        
        elif entity_type in ["ACCOUNT_NUMBER", "GOV_ID"]:
            if len(original) > 4:
                return f"{original[:2]}...{original[-2:]}"
            return f"[{entity_type}]"
        
        elif entity_type == "USERNAME":
            if "@" in original:
                return f"@{original[1:3]}..."
            elif ":" in original:
                prefix, value = original.split(":", 1)
                return f"{prefix}:{value[:3]}..."
            else:
                return f"{original[:3]}..."
        
        elif entity_type == "AADHAR_NUMBER":
            # Mask Aadhar like XXXX-XXXX-XXXX
            if len(original) >= 12:
                if "-" in original:
                    parts = original.split("-")
                    return f"{parts[0][:2]}XX-XXXX-{parts[2][-2:]}" if len(parts) == 3 else f"XXXX-XXXX-XXXX"
                else:
                    return f"XXXX-XXXX-XXXX"
            return "[AADHAR]"
        
        else:
            return f"[{entity_type}]"
    
    def _create_synthetic_value(self, entity_type: str) -> str:
        """Create synthetic fake value"""
        try:
            if entity_type == "EMAIL_ADDRESS":
                return self.faker.email()
            
            elif entity_type == "PHONE_NUMBER":
                return self.faker.phone_number()
            
            elif entity_type == "CREDIT_CARD":
                return self.faker.credit_card_number()
            
            elif entity_type == "DATE_OF_BIRTH":
                return self.faker.date_of_birth().strftime("%m/%d/%Y")
            
            elif entity_type == "API_KEY":
                chars = ['a', 'b', 'c', 'd', 'e', 'f', '0', '1', '2', '3', '4', '5', '6', '7', '8', '9']
                return f"sk-{''.join(self.faker.random_choices(chars, length=48))}"
            
            elif entity_type == "GROQ_API_KEY":
                chars = ['a', 'b', 'c', 'd', 'e', 'f', '0', '1', '2', '3', '4', '5', '6', '7', '8', '9']
                return f"g-{''.join(self.faker.random_choices(chars, length=50))}"
            
            elif entity_type == "ACCOUNT_NUMBER":
                chars = ['a', 'b', 'c', 'x', 'y', 'z', '0', '1', '2', '3', '4', '5', '6', '7', '8', '9']
                return f"acct_{''.join(self.faker.random_choices(chars, length=12))}"
            
            elif entity_type == "GOV_ID":
                if self.faker.boolean():
                    return f"{self.faker.random_int(100, 999)}-{self.faker.random_int(10, 99)}-{self.faker.random_int(1000, 9999)}"
                else:
                    chars = ['A', 'B', 'C', 'D', 'E', 'F']
                    return f"{''.join(self.faker.random_choices(chars, length=3))}{self.faker.random_int(1000000, 9999999)}"
            
            elif entity_type == "USERNAME":
                return f"{self.faker.user_name()}"
            
            elif entity_type == "AADHAR_NUMBER":
                return f"{''.join(self.faker.random_choices(['0', '1', '2', '3', '4', '5', '6', '7', '8', '9'], length=12))}"
            
            elif entity_type == "CRYPTO_KEY":
                chars = ['a', 'b', 'c', 'd', 'e', 'f', '0', '1', '2', '3', '4', '5', '6', '7', '8', '9']
                return f"xprv{''.join(self.faker.random_choices(chars, length=100))}"
            
            else:
                return f"[SYNTHETIC_{entity_type}]"
                
        except Exception:
            return f"[SYNTHETIC_{entity_type}]"
    
    def _check_for_incidents(self, results: List[RecognizerResult], text: str):
        """Check for high-risk security incidents"""
        if not self.enable_incident_alerts:
            return
        
        high_risk_entities = ["API_KEY", "GROQ_API_KEY", "CRYPTO_KEY", "CREDIT_CARD"]
        
        for result in results:
            if result.entity_type in high_risk_entities:
                original_value = text[result.start:result.end]
                
                if result.entity_type in ["API_KEY", "GROQ_API_KEY"]:
                    self.logger.warning(f"HIGH-RISK: API key detected - {result.entity_type}")
                elif result.entity_type == "CRYPTO_KEY":
                    self.logger.critical(f"CRITICAL: Cryptographic key detected - {result.entity_type}")
                elif result.entity_type == "CREDIT_CARD":
                    self.logger.warning(f"HIGH-RISK: Credit card detected - {result.entity_type}")
    
    def _create_log_entry(self, original_text: str, redacted_text: str, results: List[RecognizerResult]) -> Dict:
        """Create detailed log entry"""
        entities_detected = []
        
        for result in results:
            original_value = original_text[result.start:result.end]
            entities_detected.append({
                "type": result.entity_type,
                "original": original_value,
                "start": result.start,
                "end": result.end,
                "score": result.score,
                "replacement": redacted_text[result.start:result.end] if result.start < len(redacted_text) else "[REDACTED]"
            })
        
        return {
            "timestamp": datetime.utcnow().isoformat(),
            "mode": self.mode,
            "original_text": original_text,
            "redacted_text": redacted_text,
            "entities": entities_detected,
            "entities_count": len(results),
            "pipeline": "recognize->redact->log"
        }
    
    def _write_log_entry(self, log_entry: Dict):
        """Write log entry to audit file"""
        try:
            with open(self.log_file, "a", encoding="utf-8") as f:
                f.write(json.dumps(log_entry, ensure_ascii=False) + "\n")
        except Exception as e:
            self.logger.error(f"Failed to write log entry: {str(e)}")


# Test cases
if __name__ == "__main__":
    # Test with the provided test case
    shield = PrivacyShield(mode='strict')
    
    text = """Contact john@example.com (555)123-4567. DOB:12/25/1990.
CC:4532-1478-9012-3456. SSN:123-45-6789. Acct:acct_XYZ123789.
Groq: g-abc123def456ghi789jkl012mno345pqr678stu901vw23.
Username: johndoe_42. API: sk-proj-xyz1234567890ABCdef"""
    
    result = shield.sanitize(text)
    print("Original:", text)
    print("Redacted:", result[0])
    print("Entities detected:", len(result[1]['entities']))
    
    # Print entity details
    for entity in result[1]['entities']:
        print(f"  - {entity['type']}: {entity['original']} -> {entity['replacement']}")
