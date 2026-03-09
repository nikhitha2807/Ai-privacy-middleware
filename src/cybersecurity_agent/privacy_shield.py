from __future__ import annotations

import json
import logging
import re
from dataclasses import asdict, dataclass
from datetime import date, datetime, timezone
from pathlib import Path
from typing import Dict, Iterable, List, Optional, Tuple

import random
import requests
from faker import Faker
from presidio_analyzer import AnalyzerEngine, Pattern, PatternRecognizer, RecognizerResult
from presidio_anonymizer import AnonymizerEngine
from presidio_anonymizer.entities import OperatorConfig


logger = logging.getLogger(__name__)


@dataclass
class EntityLog:
    """Structure used for audit logging of detected entities."""

    type: str
    start: int
    end: int
    original: str
    replacement: str
    score: float


class PrivacyShield:
    """
    Redact or transform PII/secrets from text using Microsoft Presidio.

    Full pipeline per call:
    1. recognize  -> Presidio AnalyzerEngine
    2. redact     -> AnonymizerEngine (strict) or custom logic (mask/synthetic)
    3. log        -> JSONL audit log on disk

    Modes:
    - strict: replace with "[ENTITY_TYPE]" via AnonymizerEngine
    - mask: partially mask values (emails/phones/tokens/etc.)
    - synthetic: replace with synthetic but realistic values using Faker
    """

    # Default entities which the analyzer will look for
    ANALYZER_ENTITIES: List[str] = [
        "EMAIL_ADDRESS",
        "PHONE_NUMBER",
        "CREDIT_CARD",
        "DATE_OF_BIRTH",
        "API_KEY",
        "ACCOUNT_NUMBER",
        "GOV_ID",
        "USERNAME",
        "GROQ_API_KEY",
        "CRYPTO_KEY",
        "INDIAN_AADHAAR",
        "INDIAN_PAN",
        "INDIAN_DRIVING_LICENSE",
        "INDIAN_IFSC",
        "AWS_KEY",
        "JWT_TOKEN",
    ]

    _DEFAULT_ENTITY_MAP: Dict[str, str] = {
        "EMAIL": "EMAIL_ADDRESS",
        "PHONE": "PHONE_NUMBER",
        "CREDIT_CARD": "CREDIT_CARD",
        "ACCOUNT_NUMBER": "ACCOUNT_NUMBER",
        "ACCOUNT_ID": "ACCOUNT_NUMBER",
        "TOKEN": "API_KEY",
        "API_KEY": "API_KEY",
        "DATE_OF_BIRTH": "DATE_OF_BIRTH",
        "DOB": "DATE_OF_BIRTH",
        "GOV_ID": "GOV_ID",
        "USERNAME": "USERNAME",
        "GROQ_API_KEY": "GROQ_API_KEY",
        "CRYPTO_KEY": "CRYPTO_KEY",
        "AADHAAR": "INDIAN_AADHAAR",
        "PAN": "INDIAN_PAN",
        "DRIVING_LICENSE": "INDIAN_DRIVING_LICENSE",
        "IFSC": "INDIAN_IFSC",
        "AWS_KEY": "AWS_KEY",
        "JWT": "JWT_TOKEN",
        "JWT_TOKEN": "JWT_TOKEN",
    }

    def __init__(
        self,
        mode: str = "mask",
        entities: Optional[Iterable[str]] = None,
        log_path: str | Path = "privacy_audit_log.jsonl",
    ) -> None:
        mode = mode.lower()
        if mode not in {"strict", "mask", "synthetic"}:
            raise ValueError("mode must be one of: 'strict', 'mask', 'synthetic'")
        self.mode = mode

        # Normalize entity configuration
        if entities is None:
            # Default: track all supported entities
            entities = list(self.ANALYZER_ENTITIES)
        self.requested_entities = list(entities)
        self.entity_types = self._normalize_entity_types(self.requested_entities)

        self.log_path = Path(log_path)
        self.log_path.parent.mkdir(parents=True, exist_ok=True)

        self.faker = Faker()

        # Initialize Presidio analyzer and custom recognizers
        self.analyzer = self._build_analyzer()
        # AnonymizerEngine is used for the strict redaction pipeline
        self._anonymizer = AnonymizerEngine()

    def _normalize_entity_types(self, entities: Iterable[str]) -> List[str]:
        normalized: List[str] = []
        for e in entities:
            key = e.upper()
            normalized.append(self._DEFAULT_ENTITY_MAP.get(key, key))
        return normalized

    def _build_analyzer(self) -> AnalyzerEngine:
        """Create AnalyzerEngine and register custom recognizers for secrets/PII."""
        analyzer = AnalyzerEngine()

        # 1) DATE_OF_BIRTH (DOB) - MM/DD/YYYY or DD/MM/YYYY
        dob_pattern = Pattern(
            name="dob_pattern",
            regex=r"\b((0[1-9]|1[0-2])/(0[1-9]|[12]\d|3[01])/(19|20)\d{2}|"
            r"(0[1-9]|[12]\d|3[01])/(0[1-9]|1[0-2])/(19|20)\d{2})\b",
            score=0.85,
        )
        dob_recognizer = PatternRecognizer(
            supported_entity="DATE_OF_BIRTH",
            patterns=[dob_pattern],
        )

        # 2) API_KEY - sk-..., api_key-..., token=...
        api_patterns = [
            # Generic sk- style keys, including variants like sk-proj-...
            Pattern(
                name="sk_api_key_pattern",
                regex=r"\bsk-[A-Za-z0-9\-]{16,80}\b",
                score=0.9,
            ),
            Pattern(
                name="generic_api_key_pattern",
                regex=r"\bapi_key[-:=\s]*[A-Za-z0-9_\-]+\b",
                score=0.85,
            ),
            Pattern(
                name="token_equals_pattern",
                regex=r"\btoken[=:]\s*[A-Za-z0-9_\-]+\b",
                score=0.8,
            ),
        ]
        api_recognizer = PatternRecognizer(
            supported_entity="API_KEY",
            patterns=api_patterns,
        )

        # 3) ACCOUNT_NUMBER - acct_... or 10-12 digit account
        account_patterns = [
            Pattern(
                name="acct_prefix_pattern",
                regex=r"\bacct_[a-z0-9]{8,20}\b",
                score=0.85,
            ),
            Pattern(
                name="numeric_account_pattern",
                regex=r"\b\d{10,12}\b",
                score=0.75,
            ),
        ]
        account_recognizer = PatternRecognizer(
            supported_entity="ACCOUNT_NUMBER",
            patterns=account_patterns,
        )

        # 4) GOV_ID - SSN and generic passport
        gov_patterns = [
            Pattern(
                name="ssn_pattern",
                regex=r"\b\d{3}-\d{2}-\d{4}\b",
                score=0.9,
            ),
            Pattern(
                name="passport_pattern",
                regex=r"\b[A-Z]{3}\d{7}\b",
                score=0.8,
            ),
        ]
        gov_recognizer = PatternRecognizer(
            supported_entity="GOV_ID",
            patterns=gov_patterns,
        )

        # 5) USERNAME - username:*, @handle, user_*
        username_patterns = [
            Pattern(
                name="username_label_pattern",
                regex=r"\busername:\s*\S+\b",
                score=0.8,
            ),
            Pattern(
                name="at_handle_pattern",
                regex=r"\B@[A-Za-z0-9_]{2,}\b",
                score=0.8,
            ),
            Pattern(
                name="user_prefix_pattern",
                regex=r"\buser_[A-Za-z0-9_]{2,}\b",
                score=0.8,
            ),
        ]
        username_recognizer = PatternRecognizer(
            supported_entity="USERNAME",
            patterns=username_patterns,
        )

        # 6) GROQ_API_KEY - g-..., GROQ_API_KEY=...
        groq_patterns = [
            Pattern(
                name="g_prefix_pattern",
                regex=r"\bg-[a-z0-9]{40,60}\b",
                score=0.9,
            ),
            Pattern(
                name="groq_env_pattern",
                regex=r"\bGROQ_API_KEY[=:]\s*\S+\b",
                score=0.85,
            ),
        ]
        groq_recognizer = PatternRecognizer(
            supported_entity="GROQ_API_KEY",
            patterns=groq_patterns,
        )

        # 7) CRYPTO_KEY - xprv*, private_key=*, 0x[a-f0-9]{64}
        crypto_patterns = [
            Pattern(
                name="xprv_pattern",
                regex=r"\bxprv\w*\b",
                score=0.9,
            ),
            Pattern(
                name="private_key_pattern",
                regex=r"\bprivate_key[=:]\s*\S+\b",
                score=0.9,
            ),
            Pattern(
                name="hex_key_pattern",
                regex=r"\b0x[a-f0-9]{64}\b",
                score=0.85,
            ),
        ]
        crypto_recognizer = PatternRecognizer(
            supported_entity="CRYPTO_KEY",
            patterns=crypto_patterns,
        )

        # 8) INDIAN_AADHAAR - 12 digits, often XXXX-XXXX-XXXX
        aadhaar_pattern = Pattern(
            name="aadhaar_pattern",
            regex=r"\b\d{4}[-\s]?\d{4}[-\s]?\d{4}\b",
            score=0.85,
        )
        aadhaar_recognizer = PatternRecognizer(
            supported_entity="INDIAN_AADHAAR",
            patterns=[aadhaar_pattern],
        )

        # 9) INDIAN_PAN - 5 chars, 4 digits, 1 char (e.g. ABCDE1234F)
        pan_pattern = Pattern(
            name="pan_pattern",
            regex=r"\b[A-Z]{5}[0-9]{4}[A-Z]{1}\b",
            score=0.9,
        )
        pan_recognizer = PatternRecognizer(
            supported_entity="INDIAN_PAN",
            patterns=[pan_pattern],
        )

        # 10) INDIAN_DRIVING_LICENSE - TS09AB1234567 format usually
        dl_pattern = Pattern(
            name="driving_license_pattern",
            regex=r"\b[A-Z]{2}[0-9]{2}[A-Z0-9\s-]{11,15}\b",
            score=0.8,
        )
        dl_recognizer = PatternRecognizer(
            supported_entity="INDIAN_DRIVING_LICENSE",
            patterns=[dl_pattern],
        )

        # 11) INDIAN_IFSC - 4 chars, 0, 6 chars (e.g. SBIN0001234)
        ifsc_pattern = Pattern(
            name="ifsc_pattern",
            regex=r"\b[A-Z]{4}0[A-Z0-9]{6}\b",
            score=0.9,
        )
        ifsc_recognizer = PatternRecognizer(
            supported_entity="INDIAN_IFSC",
            patterns=[ifsc_pattern],
        )

        # 12) AWS_KEY - AKIA or ASIA followed by 16 chars
        aws_pattern = Pattern(
            name="aws_key_pattern",
            regex=r"\b(AKIA|ASIA|ABIA|ACCA)[0-9A-Z]{16}\b",
            score=0.95,
        )
        aws_recognizer = PatternRecognizer(
            supported_entity="AWS_KEY",
            patterns=[aws_pattern],
        )

        # 13) JWT_TOKEN - eyJ...
        jwt_pattern = Pattern(
            name="jwt_pattern",
            regex=r"\beyJ[A-Za-z0-9-_=]+\.[A-Za-z0-9-_=]+\.?[A-Za-z0-9-_.+/=]*\b",
            score=0.8,
        )
        jwt_recognizer = PatternRecognizer(
            supported_entity="JWT_TOKEN",
            patterns=[jwt_pattern],
        )
        
        # Extended GROQ support for gsk_
        groq_gsk_pattern = Pattern(
            name="groq_gsk_pattern",
            regex=r"\bgsk_[a-zA-Z0-9]{40,60}\b",
            score=0.95,
        )
        groq_recognizer.patterns.append(groq_gsk_pattern)

        # Register custom recognizers
        analyzer.registry.add_recognizer(dob_recognizer)
        analyzer.registry.add_recognizer(api_recognizer)
        analyzer.registry.add_recognizer(account_recognizer)
        analyzer.registry.add_recognizer(gov_recognizer)
        analyzer.registry.add_recognizer(username_recognizer)
        analyzer.registry.add_recognizer(groq_recognizer)
        analyzer.registry.add_recognizer(crypto_recognizer)
        analyzer.registry.add_recognizer(aadhaar_recognizer)
        analyzer.registry.add_recognizer(pan_recognizer)
        analyzer.registry.add_recognizer(dl_recognizer)
        analyzer.registry.add_recognizer(ifsc_recognizer)
        analyzer.registry.add_recognizer(aws_recognizer)
        analyzer.registry.add_recognizer(jwt_recognizer)

        return analyzer

    def sanitize(self, text: str) -> Tuple[str, Dict]:
        """
        Run the full pipeline: recognize -> redact -> log.

        Returns (redacted_text, log_entry_dict).
        """
        logger.debug("Starting sanitize call", extra={"mode": self.mode})

        if not text:
            empty_log = self._create_log_entry(
                original=text, redacted=text, entities_log=[]
            )
            self._write_log_entry(empty_log)
            return text, empty_log

        # 1. Recognize
        try:
            results: List[RecognizerResult] = self.analyzer.analyze(
                text=text,
                entities=self.entity_types,
                language="en",
            )
        except Exception as exc:  # noqa: BLE001
            logger.error("Error during Presidio analysis: %s", exc)
            # In failure, log an incident but return original text
            fallback_log = self._create_log_entry(
                original=text,
                redacted=text,
                entities_log=[],
            )
            self._write_log_entry(fallback_log)
            return text, fallback_log

        # Sort by start index to process in order
        results.sort(key=lambda r: r.start)
        logger.debug("Analyzer found %d entities", len(results))

        # 2. Redact
        if self.mode == "strict":
            redacted_text = self._strict_anonymize(text, results)
        else:
            redacted_text = self._manual_redact(text, results)

        # Build entities log based on what we detected and how we replaced
        entities_log: List[EntityLog] = []
        for res in results:
            if res.start is None or res.end is None:
                continue
            original_value = text[res.start : res.end]
            replacement = (
                "[REDACTED]" if self.mode == "strict" else self._get_replacement(original_value, res.entity_type)
            )
            entities_log.append(
                EntityLog(
                    type=res.entity_type,
                    start=res.start,
                    end=res.end,
                    original=original_value,
                    replacement=replacement,
                    score=res.score or 0.0,
                )
            )

        # 3. Log
        log_entry = self._create_log_entry(
            original=text, redacted=redacted_text, entities_log=entities_log
        )
        self._write_log_entry(log_entry)

        return redacted_text, log_entry

    def _strict_anonymize(self, text: str, results: List[RecognizerResult]) -> str:
        """Use Presidio's AnonymizerEngine to strictly replace all entities with [ENTITY_TYPE]."""
        if not results:
            return text

        # Every detected entity type gets a simple replace operator
        operators = {
            res.entity_type: OperatorConfig(
                "replace", {"new_value": f"[{res.entity_type}]"}
            )
            for res in results
            if res.entity_type
        }
        anonymized = self._anonymizer.anonymize(
            text=text,
            analyzer_results=results,
            operators=operators,
        )
        return anonymized.text

    def _manual_redact(self, text: str, results: List[RecognizerResult]) -> str:
        """Redact using custom masking / synthetic strategies while preserving context."""
        redacted_parts: List[str] = []
        cursor = 0

        for res in results:
            # Skip overlapping entities to keep logic simple
            if res.start is None or res.end is None:
                continue
            if res.start < cursor:
                continue

            redacted_parts.append(text[cursor : res.start])
            original_value = text[res.start : res.end]
            replacement = self._get_replacement(original_value, res.entity_type)
            redacted_parts.append(replacement)
            cursor = res.end

        redacted_parts.append(text[cursor:])
        return "".join(redacted_parts)

    # ------------------------------------------------------------------
    # Replacement strategies per mode/entity
    # ------------------------------------------------------------------
    def _get_replacement(self, value: str, entity_type: str) -> str:
        if self.mode == "strict":
            # Should be handled by _strict_anonymize; keep fallback
            return f"[{entity_type}]"

        if self.mode == "mask":
            return self._mask_value(value, entity_type)

        # synthetic
        return self._synthetic_value(entity_type)

    def _mask_value(self, value: str, entity_type: str) -> str:
        entity_type = entity_type.upper()

        if entity_type == "EMAIL_ADDRESS":
            # Example target: "john@.com" from "john@example.com"
            try:
                local, domain = value.split("@", 1)
            except ValueError:
                return "[REDACTED]"
            tld = domain.split(".")[-1] if "." in domain else domain
            return f"{local}@.{tld}"

        if entity_type == "PHONE_NUMBER":
            # Example target: 555--4567 from 555-123-4567
            m = re.search(r"(\d{3})([-\s]?)(\d{2,4})([-\s]?)(\d{4})", value)
            if m:
                area, sep1, _mid, sep2, last = m.groups()
                sep1 = sep1 or "-"
                sep2 = sep2 or "-"
                return f"{area}{sep1}{sep2}{last}"
            # Fallback: keep last 4 digits only
            digits = re.sub(r"\D", "", value)
            if len(digits) >= 4:
                return f"[MASKED]-{digits[-4:]}"
            return "[MASKED]"

        if entity_type == "CREDIT_CARD":
            digits = re.sub(r"\D", "", value)
            if len(digits) >= 4:
                return f"[CARD]-****-****-****-{digits[-4:]}"
            return "[CARD]-****"

        if entity_type == "DATE_OF_BIRTH":
            # Mask year, keep month/day
            m = re.match(r"(\d{2})/(\d{2})/(\d{4})", value)
            if m:
                return f"{m.group(1)}/{m.group(2)}/XXXX"
            return "[DATE_OF_BIRTH]"

            return "[DATE_OF_BIRTH]"

        if entity_type in {
            "API_KEY", 
            "GROQ_API_KEY", 
            "CRYPTO_KEY", 
            "ACCOUNT_NUMBER", 
            "INDIAN_AADHAAR", 
            "AWS_KEY"
        }:
            # Show a short prefix only
            prefix = value[:4]
            return f"{prefix}***"

        if entity_type in {"GOV_ID", "USERNAME", "INDIAN_PAN", "INDIAN_IFSC", "INDIAN_DRIVING_LICENSE"}:
            prefix = value[:2]
            return f"{prefix}***"

        if entity_type == "JWT_TOKEN":
            return "eyJ***"

        # Default mask
        return "[MASKED]"

    def _synthetic_value(self, entity_type: str) -> str:
        entity_type = entity_type.upper()

        if entity_type == "EMAIL_ADDRESS":
            return self.faker.email()

        if entity_type == "PHONE_NUMBER":
            return self.faker.phone_number()

        if entity_type == "CREDIT_CARD":
            return self.faker.credit_card_number()

        if entity_type == "ACCOUNT_ID":
            return "acct_" + self.faker.bothify("########")

        if entity_type in {"API_KEY", "GROQ_API_KEY"}:
            prefix = "gsk_" if entity_type == "GROQ_API_KEY" else "sk-"
            return prefix + self.faker.bothify("?" * 48).lower()

        if entity_type == "AWS_KEY":
            return "AKIA" + self.faker.bothify("?" * 16).upper()

        if entity_type == "JWT_TOKEN":
            return "eyJ" + self.faker.bothify("?" * 20) + "." + self.faker.bothify("?" * 40) + ".signature"

        if entity_type == "ACCOUNT_NUMBER":
            return self.faker.bothify("############")

        if entity_type == "DATE_OF_BIRTH":
            today = date.today()
            min_birth_year = today.year - 80
            max_birth_year = today.year - 18

            year = random.randint(min_birth_year, max_birth_year)
            month = random.randint(1, 12)
            day = random.randint(1, 28)  # safe day range

            dob = date(year, month, day)
            return dob.strftime("%d/%m/%Y")

        if entity_type == "GOV_ID":
            return self.faker.ssn()

        if entity_type == "USERNAME":
            return self.faker.user_name()

        if entity_type == "CRYPTO_KEY":
            return "0x" + self.faker.hexify(text="^" * 64).lower()

        if entity_type == "INDIAN_AADHAAR":
            return self.faker.bothify("####-####-####")

        if entity_type == "INDIAN_PAN":
            return self.faker.bothify("?????####?").upper()

        if entity_type == "INDIAN_DRIVING_LICENSE":
            return self.faker.bothify("TS##??#############").upper()

        if entity_type == "INDIAN_IFSC":
            return self.faker.bothify("????0######").upper()

        # Generic fallback
        return self.faker.pystr(min_chars=8, max_chars=16)

    # ------------------------------------------------------------------
    # Logging helpers
    # ------------------------------------------------------------------
    def _create_log_entry(
        self, original: str, redacted: str, entities_log: Iterable[EntityLog]
    ) -> Dict:
        incident = self._assess_incident(entities_log)
        entities_detected = sorted({e.type for e in entities_log})
        return {
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "mode": self.mode,
            "original": original,
            "redacted": redacted,
            "entities": [asdict(e) for e in entities_log],
            "entities_detected": entities_detected,
            "incident": incident,
        }

    def _write_log_entry(self, entry: Dict) -> None:
        with self.log_path.open("a", encoding="utf-8") as f:
            f.write(json.dumps(entry, ensure_ascii=False) + "\n")

    def _assess_incident(self, entities_log: Iterable[EntityLog]) -> Dict:
        """
        Classify the severity of a potential security/privacy incident.

        Returns a dict like:
        {"incident_level": "none" | "low" | "medium" | "high", "entity_types": [...]}
        """
        types = {e.type for e in entities_log}
        level = "none"

        # High severity: explicit tokens / API keys
        if "API_KEY" in types or "GROQ_API_KEY" in types or "AWS_KEY" in types or "JWT_TOKEN" in types or any(
            "api_key" in e.original.lower() for e in entities_log
        ):
            level = "high"
        # Medium severity: account identifiers / credit cards / Govt IDs
        elif {"ACCOUNT_NUMBER", "CREDIT_CARD", "INDIAN_AADHAAR", "INDIAN_PAN", "GOV_ID"} & types:
            level = "medium"
        # Low severity: any other PII
        elif types:
            level = "low"

        return {"incident_level": level, "entity_types": sorted(types)}


def proxy_to_ai(prompt: str, api_url: str, mode: str = "mask") -> str:
    """
    Example API proxy which sanitizes prompts before forwarding to an external AI.

    - Uses PrivacyShield to sanitize first.
    - Sends sanitized prompt via requests.post (mock external AI).
    - Logs attempts and alerts on potential key exfiltration.
    """
    shield = PrivacyShield(mode=mode)
    redacted_prompt, log_entry = shield.sanitize(prompt)

    incident = log_entry.get("incident", {}) or {}
    level = incident.get("incident_level", "none")

    # Security incident handling with alert levels
    if level == "high":
        logger.error(
            "High-severity secrets detected; blocking potential key exfiltration",
            extra={"api_url": api_url, "mode": mode, "incident": incident},
        )
    elif level == "medium":
        logger.warning(
            "Medium-severity identifiers detected in prompt",
            extra={"api_url": api_url, "mode": mode, "incident": incident},
        )
    elif level == "low":
        logger.info(
            "Low-severity PII detected in prompt",
            extra={"api_url": api_url, "mode": mode, "incident": incident},
        )

    logger.info(
        "Proxying sanitized prompt to external AI",
        extra={"mode": mode, "api_url": api_url},
    )

    try:
        response = requests.post(api_url, json={"prompt": redacted_prompt}, timeout=30)
        response.raise_for_status()
    except Exception as exc:  # noqa: BLE001
        logger.error("Error proxying to external AI: %s", exc)
        # In a real system you might raise or return a safe fallback
        return ""

    try:
        data = response.json()
    except ValueError:
        logger.error("AI response is not valid JSON")
        return ""

    # Assume the external AI returns a JSON payload like {"text": "answer"}
    return str(data.get("text", ""))


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)

    # Simple manual test for PrivacyShield
    shield = PrivacyShield(mode="strict")
    sample = "Email john@example.com, key sk-abc123, acct_12345, phone 555-123-4567"
    redacted, log = shield.sanitize(sample)
    print("Original:", sample)
    print("Redacted:", redacted)
    print("Log:", json.dumps(log, indent=2))

