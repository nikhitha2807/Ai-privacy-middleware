"""
FastAPI Proxy & SDK Wrapper for PII Middleware System
Provides REST API endpoints and SDK client for privacy protection
"""

from fastapi import FastAPI, HTTPException, Depends, Request
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from pydantic import BaseModel, Field
from typing import Dict, List, Optional, Any
import json
import logging
import requests
from datetime import datetime
import uuid
import asyncio
from contextlib import asynccontextmanager

from hackkk.tools.privacy_shield import PrivacyShield


# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('api_proxy.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

# Security
security = HTTPBearer()

# Global PrivacyShield instance
privacy_shield = PrivacyShield(mode='strict', entities=['EMAIL', 'PHONE', 'TOKEN', 'ACCOUNT_ID', 'CREDIT_CARD'])


# Request/Response Models
class SanitizeRequest(BaseModel):
    text: str = Field(..., description="Text to sanitize for PII")
    mode: Optional[str] = Field("strict", description="Sanitization mode: strict, mask, synthetic")
    entities: Optional[List[str]] = Field(None, description="Entities to detect and redact")


class SanitizeResponse(BaseModel):
    redacted_text: str = Field(..., description="Sanitized text")
    log_entry: Dict[str, Any] = Field(..., description="Detailed log entry")
    request_id: str = Field(..., description="Unique request identifier")
    timestamp: str = Field(..., description="Processing timestamp")


class ProxyAIRequest(BaseModel):
    text: str = Field(..., description="Text to send to AI (will be sanitized)")
    target_ai_url: str = Field(..., description="Target AI API endpoint")
    mode: Optional[str] = Field("strict", description="Sanitization mode")
    ai_headers: Optional[Dict[str, str]] = Field(None, description="Additional headers for AI request")
    ai_payload: Optional[Dict[str, Any]] = Field(None, description="Additional payload for AI request")


class ProxyAIResponse(BaseModel):
    original_text: str = Field(..., description="Original input text")
    sanitized_text: str = Field(..., description="Text sent to AI")
    ai_response: Dict[str, Any] = Field(..., description="Response from AI")
    request_id: str = Field(..., description="Unique request identifier")
    timestamp: str = Field(..., description="Processing timestamp")


# FastAPI app with lifecycle management
@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup
    logger.info("🚀 PII Middleware API Proxy starting up...")
    yield
    # Shutdown
    logger.info("🛑 PII Middleware API Proxy shutting down...")


app = FastAPI(
    title="PII Middleware API Proxy",
    description="FastAPI proxy for privacy protection with PII sanitization",
    version="1.0.0",
    lifespan=lifespan
)


# Middleware for request logging
@app.middleware("http")
async def log_requests(request: Request, call_next):
    request_id = str(uuid.uuid4())
    start_time = datetime.utcnow()
    
    # Log request
    logger.info(f"[{request_id}] {request.method} {request.url.path} - Request started")
    
    response = await call_next(request)
    
    # Log response
    process_time = (datetime.utcnow() - start_time).total_seconds()
    logger.info(f"[{request_id}] {request.method} {request.url.path} - {response.status_code} - {process_time:.3f}s")
    
    response.headers["X-Request-ID"] = request_id
    return response


# Authentication dependency
async def verify_token(credentials: HTTPAuthorizationCredentials = Depends(security)):
    """Simple token verification - in production, use proper auth"""
    if credentials.credentials == "pii-middleware-token-2024":
        return credentials.credentials
    else:
        logger.warning(f"Invalid authentication attempt: {credentials.credentials[:10]}...")
        raise HTTPException(status_code=401, detail="Invalid authentication token")


# Health check endpoint
@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "service": "PII Middleware API Proxy",
        "timestamp": datetime.utcnow().isoformat(),
        "version": "1.0.0"
    }


# Sanitize endpoint
@app.post("/sanitize", response_model=SanitizeResponse)
async def sanitize_text(
    request: SanitizeRequest,
    auth_token: str = Depends(verify_token)
):
    """
    Sanitize text containing PII using PrivacyShield
    
    Args:
        request: Sanitization request with text and options
        auth_token: Authentication token
        
    Returns:
        Sanitized text and detailed log entry
    """
    request_id = str(uuid.uuid4())
    timestamp = datetime.utcnow().isoformat()
    
    try:
        logger.info(f"[{request_id}] Sanitize request received - Mode: {request.mode}")
        
        # Create PrivacyShield instance with requested mode
        shield = PrivacyShield(
            mode=request.mode,
            entities=request.entities or ['EMAIL', 'PHONE', 'TOKEN', 'ACCOUNT_ID', 'CREDIT_CARD']
        )
        
        # Sanitize the text
        redacted_text, log_entry = shield.sanitize(request.text)
        
        # Add request metadata to log
        log_entry.update({
            "request_id": request_id,
            "api_endpoint": "/sanitize",
            "auth_verified": True,
            "timestamp": timestamp
        })
        
        logger.info(f"[{request_id}] Sanitization completed - Entities found: {len(log_entry['entities'])}")
        
        return SanitizeResponse(
            redacted_text=redacted_text,
            log_entry=log_entry,
            request_id=request_id,
            timestamp=timestamp
        )
        
    except Exception as e:
        logger.error(f"[{request_id}] Sanitization failed: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Sanitization failed: {str(e)}")


# Proxy AI endpoint
@app.post("/proxy_ai", response_model=ProxyAIResponse)
async def proxy_to_ai(
    request: ProxyAIRequest,
    auth_token: str = Depends(verify_token)
):
    """
    Proxy text to AI service with PII sanitization
    
    Args:
        request: Proxy request with text and target AI URL
        auth_token: Authentication token
        
    Returns:
        AI response with sanitization details
    """
    request_id = str(uuid.uuid4())
    timestamp = datetime.utcnow().isoformat()
    
    try:
        logger.info(f"[{request_id}] AI Proxy request - Target: {request.target_ai_url}")
        
        # Step 1: Sanitize the input text
        shield = PrivacyShield(mode=request.mode)
        sanitized_text, sanitize_log = shield.sanitize(request.text)
        
        logger.info(f"[{request_id}] Text sanitized - Original length: {len(request.text)}, Sanitized: {len(sanitized_text)}")
        
        # Step 2: Prepare AI request
        ai_headers = {
            "Content-Type": "application/json",
            "User-Agent": "PII-Middleware-Proxy/1.0"
        }
        
        if request.ai_headers:
            ai_headers.update(request.ai_headers)
        
        # Prepare payload
        ai_payload = {
            "text": sanitized_text,
            "request_id": request_id,
            "sanitized_by": "pii-middleware"
        }
        
        if request.ai_payload:
            ai_payload.update(request.ai_payload)
        
        # Step 3: Make mock AI call (in production, replace with real requests.post)
        try:
            # Mock AI response for demonstration
            mock_ai_response = {
                "status": "success",
                "data": f"Mock AI response for sanitized text: {sanitized_text[:100]}...",
                "request_id": request_id,
                "processed_at": timestamp,
                "model": "mock-ai-model",
                "tokens_processed": len(sanitized_text.split())
            }
            
            logger.info(f"[{request_id}] Mock AI call completed successfully")
            
        except Exception as ai_error:
            logger.error(f"[{request_id}] AI call failed: {str(ai_error)}")
            mock_ai_response = {
                "status": "error",
                "error": str(ai_error),
                "request_id": request_id
            }
        
        # Step 4: Log the proxy request
        proxy_log = {
            "request_id": request_id,
            "timestamp": timestamp,
            "original_text": request.text,
            "sanitized_text": sanitized_text,
            "target_ai_url": request.target_ai_url,
            "sanitize_mode": request.mode,
            "ai_response": mock_ai_response,
            "auth_verified": True
        }
        
        # Save to proxy log file
        with open("ai_proxy_requests.jsonl", "a") as f:
            f.write(json.dumps(proxy_log) + "\n")
        
        logger.info(f"[{request_id}] Proxy request completed successfully")
        
        return ProxyAIResponse(
            original_text=request.text,
            sanitized_text=sanitized_text,
            ai_response=mock_ai_response,
            request_id=request_id,
            timestamp=timestamp
        )
        
    except Exception as e:
        logger.error(f"[{request_id}] Proxy request failed: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Proxy request failed: {str(e)}")


# SDK Wrapper Class
class MiddlewareClient:
    """
    SDK wrapper for PII Middleware API Proxy
    """
    
    def __init__(self, base_url: str = "http://localhost:8000", auth_token: str = "Bearer pii-middleware-token-2024"):
        """
        Initialize SDK client
        
        Args:
            base_url: Base URL of the API proxy
            auth_token: Authentication token
        """
        self.base_url = base_url.rstrip('/')
        self.auth_token = auth_token
        self.session = requests.Session()
        self.session.headers.update({
            "Authorization": self.auth_token,
            "Content-Type": "application/json"
        })
    
    def sanitize(self, text: str, mode: str = "strict", entities: Optional[List[str]] = None) -> Dict[str, Any]:
        """
        Sanitize text using the API proxy
        
        Args:
            text: Text to sanitize
            mode: Sanitization mode
            entities: Entities to detect
            
        Returns:
            Sanitization response
        """
        try:
            payload = {
                "text": text,
                "mode": mode,
                "entities": entities
            }
            
            response = self.session.post(
                f"{self.base_url}/sanitize",
                json=payload
            )
            response.raise_for_status()
            
            return response.json()
            
        except requests.exceptions.RequestException as e:
            logger.error(f"SDK sanitize request failed: {str(e)}")
            raise Exception(f"Sanitize request failed: {str(e)}")
    
    def chat(self, text: str, target_ai_url: str, mode: str = "strict", **kwargs) -> Dict[str, Any]:
        """
        Send chat message through AI proxy with sanitization
        
        Args:
            text: Message text (will be sanitized)
            target_ai_url: Target AI API URL
            mode: Sanitization mode
            **kwargs: Additional parameters for AI request
            
        Returns:
            AI response with sanitization details
        """
        try:
            payload = {
                "text": text,
                "target_ai_url": target_ai_url,
                "mode": mode
            }
            
            # Add optional parameters
            if kwargs.get("headers"):
                payload["ai_headers"] = kwargs["headers"]
            if kwargs.get("payload"):
                payload["ai_payload"] = kwargs["payload"]
            
            response = self.session.post(
                f"{self.base_url}/proxy_ai",
                json=payload
            )
            response.raise_for_status()
            
            return response.json()
            
        except requests.exceptions.RequestException as e:
            logger.error(f"SDK chat request failed: {str(e)}")
            raise Exception(f"Chat request failed: {str(e)}")
    
    def health_check(self) -> Dict[str, Any]:
        """
        Check API health status
        
        Returns:
            Health status
        """
        try:
            response = self.session.get(f"{self.base_url}/health")
            response.raise_for_status()
            return response.json()
        except requests.exceptions.RequestException as e:
            logger.error(f"Health check failed: {str(e)}")
            raise Exception(f"Health check failed: {str(e)}")


# Export SDK client
__all__ = ["MiddlewareClient", "app"]


if __name__ == "__main__":
    import uvicorn
    
    print("🚀 Starting PII Middleware API Proxy...")
    print("📝 Available endpoints:")
    print("  - POST /sanitize - Sanitize text with PII protection")
    print("  - POST /proxy_ai - Proxy to AI with sanitization")
    print("  - GET /health - Health check")
    print("🔐 Authentication: Bearer token required")
    print("📊 Logs: api_proxy.log, ai_proxy_requests.jsonl")
    print()
    
    uvicorn.run(
        "api_proxy:app",
        host="0.0.0.0",
        port=8000,
        reload=True,
        log_level="info"
    )
