"""
AI Privacy Middleware FastAPI Application
"""

from fastapi import FastAPI, HTTPException, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from typing import Dict, Any
import logging
import json
from datetime import datetime

from ..middleware.privacy import PrivacyMiddleware

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Initialize FastAPI app
app = FastAPI(
    title="AI Privacy Middleware",
    description="Middleware for PII detection, redaction, and prompt injection protection",
    version="1.0.0"
)

# Initialize privacy middleware
privacy_middleware = PrivacyMiddleware()

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.middleware("http")
async def log_requests(request: Request, call_next):
    """Log incoming requests"""
    start_time = datetime.now()
    
    # Log request
    logger.info(f"Request: {request.method} {request.url}")
    
    response = await call_next(request)
    
    # Log response
    process_time = (datetime.now() - start_time).total_seconds()
    logger.info(f"Response: {response.status_code} - {process_time:.4f}s")
    
    return response

@app.get("/")
async def root():
    """Root endpoint"""
    return {
        "message": "AI Privacy Middleware API",
        "version": "1.0.0",
        "status": "active"
    }

@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "timestamp": datetime.now().isoformat(),
        "service": "ai-privacy-middleware"
    }

@app.post("/process")
async def process_text(request: Dict[str, Any]):
    """
    Process text for PII detection and redaction
    
    Expected payload:
    {
        "text": "Text to process",
        "options": {
            "redact_pii": true,
            "detect_injection": true
        }
    }
    """
    try:
        if "text" not in request:
            raise HTTPException(status_code=400, detail="Missing 'text' field in request")
        
        text = request["text"]
        options = request.get("options", {})
        
        # Process the request
        result = privacy_middleware.process_request({"text": text})
        
        # Log the processing
        logger.info(f"Processed text: {len(text)} chars, PII found: {len(result['pii_entities'])}, "
                   f"Injection: {result['injection_analysis']['is_injection']}")
        
        return result
        
    except Exception as e:
        logger.error(f"Error processing request: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Processing error: {str(e)}")

@app.post("/detect-pii")
async def detect_pii_only(request: Dict[str, Any]):
    """Detect PII in text without redaction"""
    try:
        if "text" not in request:
            raise HTTPException(status_code=400, detail="Missing 'text' field in request")
        
        text = request["text"]
        entities = privacy_middleware.detect_pii(text)
        
        return {
            "text": text,
            "pii_entities": [
                {
                    "type": e.entity_type,
                    "text": e.text,
                    "start": e.start,
                    "end": e.end,
                    "risk_level": e.risk_level.value,
                    "confidence": e.confidence
                } for e in entities
            ],
            "pii_count": len(entities)
        }
        
    except Exception as e:
        logger.error(f"Error detecting PII: {str(e)}")
        raise HTTPException(status_code=500, detail=f"PII detection error: {str(e)}")

@app.post("/detect-injection")
async def detect_injection_only(request: Dict[str, Any]):
    """Detect prompt injection attempts"""
    try:
        if "text" not in request:
            raise HTTPException(status_code=400, detail="Missing 'text' field in request")
        
        text = request["text"]
        injection_result = privacy_middleware.detect_prompt_injection(text)
        
        return {
            "text": text,
            "injection_analysis": injection_result
        }
        
    except Exception as e:
        logger.error(f"Error detecting injection: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Injection detection error: {str(e)}")

@app.get("/stats")
async def get_stats():
    """Get service statistics"""
    return {
        "service": "ai-privacy-middleware",
        "version": "1.0.0",
        "uptime": "active",
        "features": [
            "PII detection",
            "PII redaction", 
            "Prompt injection detection",
            "Request filtering"
        ]
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
