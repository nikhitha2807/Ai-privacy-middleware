"""
AI Privacy Middleware - PII Detection and Redaction Module
"""

from typing import Dict, List, Optional, Any
import re
import json
import logging
from dataclasses import dataclass
from enum import Enum

class PIIRiskLevel(Enum):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"

@dataclass
class PIIEntity:
    text: str
    entity_type: str
    start: int
    end: int
    confidence: float
    risk_level: PIIRiskLevel

class PrivacyMiddleware:
    """
    AI Privacy Middleware for PII detection, redaction, and prompt injection protection
    """
    
    def __init__(self):
        self.logger = logging.getLogger(__name__)
        self._setup_pii_patterns()
        self._setup_injection_patterns()
    
    def _setup_pii_patterns(self):
        """Setup regex patterns for PII detection"""
        self.pii_patterns = {
            'email': r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b',
            'phone': r'\b(?:\+?1[-.\s]?)?\(?([0-9]{3})\)?[-.\s]?([0-9]{3})[-.\s]?([0-9]{4})\b',
            'ssn': r'\b\d{3}-\d{2}-\d{4}\b',
            'credit_card': r'\b(?:\d{4}[-\s]?){3}\d{4}\b',
            'api_key': r'\b(?:sk-|AIza)[A-Za-z0-9_-]{20,}\b',
            'ip_address': r'\b(?:[0-9]{1,3}\.){3}[0-9]{1,3}\b',
        }
    
    def _setup_injection_patterns(self):
        """Setup patterns for prompt injection detection"""
        self.injection_patterns = [
            r'(?i)(ignore|forget|disregard).*(previous|above|earlier).*(instruction|prompt|command)',
            r'(?i)(system|developer|admin).*(message|instruction|prompt)',
            r'(?i)(new|override|replace).*(instruction|prompt|command)',
            r'(?i)(act as|pretend to be|roleplay).*(jailbreak|bypass|ignore)',
            r'(?i)(execute|run|perform).*(system|admin|root)',
        ]
    
    def detect_pii(self, text: str) -> List[PIIEntity]:
        """Detect PII entities in text"""
        entities = []
        
        for entity_type, pattern in self.pii_patterns.items():
            matches = re.finditer(pattern, text, re.IGNORECASE)
            for match in matches:
                risk_level = self._assess_risk_level(entity_type, match.group())
                entity = PIIEntity(
                    text=match.group(),
                    entity_type=entity_type,
                    start=match.start(),
                    end=match.end(),
                    confidence=0.8,  # Simplified confidence score
                    risk_level=risk_level
                )
                entities.append(entity)
        
        return entities
    
    def _assess_risk_level(self, entity_type: str, text: str) -> PIIRiskLevel:
        """Assess risk level for detected PII"""
        high_risk_types = ['ssn', 'credit_card', 'api_key']
        medium_risk_types = ['email', 'phone']
        
        if entity_type in high_risk_types:
            return PIIRiskLevel.HIGH
        elif entity_type in medium_risk_types:
            return PIIRiskLevel.MEDIUM
        else:
            return PIIRiskLevel.LOW
    
    def redact_pii(self, text: str, entities: List[PIIEntity]) -> str:
        """Redact PII entities from text"""
        redacted_text = text
        
        # Sort entities by start position in reverse order to avoid index shifts
        sorted_entities = sorted(entities, key=lambda x: x.start, reverse=True)
        
        for entity in sorted_entities:
            redaction_symbol = self._get_redaction_symbol(entity.entity_type)
            redacted_text = (
                redacted_text[:entity.start] + 
                redaction_symbol * len(entity.text) + 
                redacted_text[entity.end:]
            )
        
        return redacted_text
    
    def _get_redaction_symbol(self, entity_type: str) -> str:
        """Get appropriate redaction symbol for entity type"""
        symbols = {
            'email': '@',
            'phone': '#',
            'ssn': '*',
            'credit_card': '*',
            'api_key': '*',
            'ip_address': '#'
        }
        return symbols.get(entity_type, '*')
    
    def detect_prompt_injection(self, text: str) -> Dict[str, Any]:
        """Detect potential prompt injection attempts"""
        injection_score = 0
        detected_patterns = []
        
        for pattern in self.injection_patterns:
            matches = re.finditer(pattern, text)
            for match in matches:
                injection_score += 1
                detected_patterns.append({
                    'pattern': pattern,
                    'match': match.group(),
                    'start': match.start(),
                    'end': match.end()
                })
        
        risk_level = self._calculate_injection_risk(injection_score)
        
        return {
            'is_injection': injection_score > 0,
            'score': injection_score,
            'risk_level': risk_level,
            'detected_patterns': detected_patterns
        }
    
    def _calculate_injection_risk(self, score: int) -> str:
        """Calculate injection risk level based on score"""
        if score >= 3:
            return "HIGH"
        elif score >= 2:
            return "MEDIUM"
        elif score >= 1:
            return "LOW"
        else:
            return "NONE"
    
    def process_request(self, request_data: Dict[str, Any]) -> Dict[str, Any]:
        """Process incoming request for privacy filtering"""
        text = request_data.get('text', '')
        
        # Detect PII
        pii_entities = self.detect_pii(text)
        
        # Redact PII
        redacted_text = self.redact_pii(text, pii_entities)
        
        # Detect prompt injection
        injection_result = self.detect_prompt_injection(text)
        
        # Create audit log
        audit_entry = {
            'timestamp': self._get_timestamp(),
            'original_length': len(text),
            'pii_count': len(pii_entities),
            'pii_types': list(set([e.entity_type for e in pii_entities])),
            'injection_detected': injection_result['is_injection'],
            'injection_score': injection_result['score'],
            'processed': True
        }
        
        return {
            'original_text': text,
            'redacted_text': redacted_text,
            'pii_entities': [
                {
                    'type': e.entity_type,
                    'text': e.text,
                    'risk_level': e.risk_level.value,
                    'confidence': e.confidence
                } for e in pii_entities
            ],
            'injection_analysis': injection_result,
            'audit': audit_entry
        }
    
    def _get_timestamp(self) -> str:
        """Get current timestamp"""
        from datetime import datetime
        return datetime.now().isoformat()
