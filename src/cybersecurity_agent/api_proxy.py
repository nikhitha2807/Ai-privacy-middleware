from __future__ import annotations

import json
import logging
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, Optional
from uuid import uuid4

import requests
from fastapi import Depends, FastAPI, Header, HTTPException, Request
from pydantic import BaseModel, Field

from .privacy_shield import PrivacyShield, proxy_to_ai

API_LOG_PATH = Path("api_proxy.log")
AI_PROXY_AUDIT_PATH = Path("ai_proxy_requests.jsonl")
AUTH_TOKEN = "pii-middleware-token-2024"


def _configure_logging() -> logging.Logger:
    logger = logging.getLogger("api_proxy")
    logger.setLevel(logging.INFO)

    if not logger.handlers:
        formatter = logging.Formatter(
            "%(asctime)s [%(levelname)s] [%(name)s] %(message)s"
        )

        file_handler = logging.FileHandler(API_LOG_PATH, encoding="utf-8")
        file_handler.setFormatter(formatter)
        logger.addHandler(file_handler)

        stream_handler = logging.StreamHandler()
        stream_handler.setFormatter(formatter)
        logger.addHandler(stream_handler)

    return logger


logger = _configure_logging()

app = FastAPI(title="PrivacyShield Middleware Proxy", version="0.1.0")


# ---------------------------------------------------------------------------
# Request / response models
# ---------------------------------------------------------------------------


class SanitizeRequest(BaseModel):
    text: str = Field(..., description="Raw text which may contain PII or secrets.")
    mode: str = Field(
        default="mask",
        description="PrivacyShield mode: 'strict', 'mask', or 'synthetic'.",
    )


class SanitizeResponse(BaseModel):
    request_id: str
    redacted: str
    log: Dict[str, Any]


class ProxyAIRequest(BaseModel):
    text: str = Field(..., description="User prompt text to send to the target AI.")
    target_ai_url: str = Field(..., description="Full URL of the downstream AI API.")
    mode: str = Field(
        default="mask",
        description="PrivacyShield mode: 'strict', 'mask', or 'synthetic'.",
    )


class ProxyAIResponse(BaseModel):
    request_id: str
    sanitized_prompt: str
    ai_response: Optional[str]
    log: Dict[str, Any]


def _log_auth(request: Request, request_id: str, token_ok: bool) -> None:
    """Basic auth and request logging helper."""
    logger.info(
        "Incoming request",
        extra={
            "request_id": request_id,
            "path": request.url.path,
            "client": request.client.host if request.client else None,
            "auth_ok": token_ok,
        },
    )


def verify_bearer_token(
    authorization: Optional[str] = Header(default=None, alias="Authorization"),
) -> str:
    """Validate Bearer token for all protected endpoints."""
    if not authorization or not authorization.startswith("Bearer "):
        raise HTTPException(status_code=401, detail="Missing Bearer token")

    token = authorization.removeprefix("Bearer ").strip()
    if token != AUTH_TOKEN:
        raise HTTPException(status_code=403, detail="Invalid token")
    return token


@app.get("/health")
async def health() -> Dict[str, str]:
    """Simple health check endpoint."""
    return {"status": "ok"}


@app.post("/sanitize", response_model=SanitizeResponse)
async def sanitize_endpoint(
    payload: SanitizeRequest,
    request: Request,
    _token: str = Depends(verify_bearer_token),
) -> SanitizeResponse:
    """
    Sanitize text using PrivacyShield.

    Request JSON: {"text": "...", "mode": "strict|mask|synthetic"}
    Response JSON: {"redacted": "...", "log": {...}}
    """
    request_id = str(uuid4())
    _log_auth(request, request_id, token_ok=True)

    try:
        shield = PrivacyShield(mode=payload.mode)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc

    redacted, log = shield.sanitize(payload.text)
    return SanitizeResponse(request_id=request_id, redacted=redacted, log=log)


@app.post("/proxy_ai", response_model=ProxyAIResponse)
async def proxy_ai_endpoint(
    payload: ProxyAIRequest,
    request: Request,
    _token: str = Depends(verify_bearer_token),
) -> ProxyAIResponse:
    """
    Sanitize text, then proxy it to a downstream AI API.

    Request JSON: {"text": "...", "target_ai_url": "...", "mode": "..."}
    Response JSON: {"sanitized_prompt": "...", "ai_response": "...", "log": {...}}
    """
    request_id = str(uuid4())
    _log_auth(request, request_id, token_ok=True)

    # First, sanitize and build log via PrivacyShield
    shield = PrivacyShield(mode=payload.mode)
    sanitized_text, log_entry = shield.sanitize(payload.text)

    # Option 1: use the existing proxy_to_ai helper (for consistency)
    ai_text = ""
    try:
        ai_text = proxy_to_ai(prompt=payload.text, api_url=payload.target_ai_url, mode=payload.mode)
    except Exception as exc:  # noqa: BLE001
        logger.error("Error when proxying to downstream AI: %s", exc)

    # Write AI proxy audit trail
    AI_PROXY_AUDIT_PATH.parent.mkdir(parents=True, exist_ok=True)
    with AI_PROXY_AUDIT_PATH.open("a", encoding="utf-8") as f:
        f.write(
            json.dumps(
                {
                    "timestamp": datetime.now(timezone.utc).isoformat(),
                    "request_id": request_id,
                    "client": request.client.host if request.client else None,
                    "target_ai_url": payload.target_ai_url,
                    "mode": payload.mode,
                    "sanitized_prompt": sanitized_text,
                    "incident": log_entry.get("incident", {}),
                },
                ensure_ascii=False,
            )
            + "\n"
        )

    return ProxyAIResponse(
        request_id=request_id,
        sanitized_prompt=sanitized_text,
        ai_response=ai_text or None,
        log=log_entry,
    )


# ---------------------------------------------------------------------------
# Simple SDK wrapper for clients
# ---------------------------------------------------------------------------


class MiddlewareClient:
    """
    Minimal SDK-style client for interacting with the middleware proxy.

    Example:
        client = MiddlewareClient("http://localhost:8000")
        answer = client.chat("Contact john@example.com api_key=sk-123")
    """

    def __init__(self, base_url: str, api_key: Optional[str] = None) -> None:
        self.base_url = base_url.rstrip("/")
        self.api_key = api_key

    def _headers(self) -> Dict[str, str]:
        headers: Dict[str, str] = {"Content-Type": "application/json"}
        if self.api_key:
            headers["Authorization"] = f"Bearer {self.api_key}"
        return headers

    def sanitize(self, text: str, mode: str = "mask") -> SanitizeResponse:
        """Call the /sanitize endpoint and return the parsed response."""
        url = f"{self.base_url}/sanitize"
        resp = requests.post(
            url,
            json={"text": text, "mode": mode},
            headers=self._headers(),
            timeout=30,
        )
        resp.raise_for_status()
        data = resp.json()
        return SanitizeResponse(**data)

    def chat(self, text: str, target_ai_url: str, mode: str = "mask") -> ProxyAIResponse:
        """
        High-level chat-style call:
        - Sanitizes text.
        - Proxies to downstream AI via /proxy_ai.
        """
        url = f"{self.base_url}/proxy_ai"
        resp = requests.post(
            url,
            json={"text": text, "target_ai_url": target_ai_url, "mode": mode},
            headers=self._headers(),
            timeout=60,
        )
        resp.raise_for_status()
        data = resp.json()
        return ProxyAIResponse(**data)


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    import uvicorn

    uvicorn.run("cybersecurity_agent.api_proxy:app", host="0.0.0.0", port=8000, reload=False)

