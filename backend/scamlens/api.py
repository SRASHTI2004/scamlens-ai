"""FastAPI app: analysis endpoint + static frontend.

Privacy: message text is processed in memory and never written to disk, a database or logs.
"""
from __future__ import annotations

import time
from collections import defaultdict, deque
from pathlib import Path

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field, ValidationError
from starlette.concurrency import run_in_threadpool

from . import ENGINE_VERSION, InputError, analyze
from .engine import MAX_CHARS, load_rules

ROOT = Path(__file__).resolve().parents[2]
MAX_BODY_BYTES = 32_000
RATE_LIMIT = 60          # requests
RATE_WINDOW = 60.0       # seconds

CSP = ("default-src 'self'; script-src 'self'; style-src 'self'; img-src 'self' data:; "
       "connect-src 'self'; font-src 'self'; object-src 'none'; base-uri 'none'; frame-ancestors 'none'; form-action 'self'")

app = FastAPI(title="ScamLens AI", version=ENGINE_VERSION, docs_url=None, redoc_url=None, openapi_url=None)
_hits: dict[str, deque] = defaultdict(deque)


class AnalyzeRequest(BaseModel):
    text: str = Field(..., max_length=MAX_CHARS, description="Message text to analyse")


@app.middleware("http")
async def guard(request: Request, call_next):
    is_api = request.url.path.startswith("/api/")
    if is_api:
        ip = request.client.host if request.client else "unknown"
        now = time.monotonic()
        q = _hits[ip]
        while q and now - q[0] > RATE_WINDOW:
            q.popleft()
        if len(q) >= RATE_LIMIT:
            retry = max(1, int(RATE_WINDOW - (now - q[0])) + 1)
            resp = JSONResponse({"error": "rate_limited"}, status_code=429, headers={"Retry-After": str(retry)})
        else:
            q.append(now)
            resp = await call_next(request)
    else:
        resp = await call_next(request)
    resp.headers["Content-Security-Policy"] = CSP
    resp.headers["X-Content-Type-Options"] = "nosniff"
    resp.headers["Referrer-Policy"] = "no-referrer"
    resp.headers["X-Frame-Options"] = "DENY"
    resp.headers["Permissions-Policy"] = "camera=(), microphone=(), geolocation=()"
    if is_api:
        resp.headers["Cache-Control"] = "no-store"
    return resp


@app.get("/api/health")
def health():
    return {"status": "ok", "engine": "scamlens-rules", "version": ENGINE_VERSION, "kind": "deterministic-rules"}


async def read_analysis_request(request: Request) -> AnalyzeRequest | JSONResponse:
    payload = bytearray()
    async for chunk in request.stream():
        if len(payload) + len(chunk) > MAX_BODY_BYTES:
            return JSONResponse({"error": "payload_too_large"}, status_code=413)
        payload.extend(chunk)
    try:
        return AnalyzeRequest.model_validate_json(payload)
    except ValidationError:
        return JSONResponse({"error": "invalid_message"}, status_code=422)


@app.post("/api/analyze")
async def analyze_endpoint(request: Request):
    body = await read_analysis_request(request)
    if isinstance(body, JSONResponse):
        return body
    try:
        return await run_in_threadpool(analyze, body.text)
    except InputError:
        return JSONResponse({"error": "invalid_message"}, status_code=422)


@app.get("/api/rules-version")
def rules_version():
    return {"rules": load_rules()["version"]}


app.mount("/shared", StaticFiles(directory=ROOT / "shared"), name="shared")
app.mount("/", StaticFiles(directory=ROOT / "frontend", html=True), name="frontend")
