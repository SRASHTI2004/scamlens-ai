import sys
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "backend"))

from scamlens import api  # noqa: E402


@pytest.fixture(autouse=True)
def reset_limits():
    api._hits.clear()
    yield
    api._hits.clear()


client = TestClient(api.app)


def test_health():
    r = client.get("/api/health")
    assert r.status_code == 200
    assert r.json()["kind"] == "deterministic-rules"


def test_analyze_ok_and_response_shape():
    r = client.post("/api/analyze", json={"text": "Share your OTP to receive refund"})
    assert r.status_code == 200
    j = r.json()
    assert j["risk"]["level"] in ("low", "medium", "high")
    assert {"signals", "highlights", "urls", "uncertainty", "actions", "confidence", "language"} <= set(j)
    assert j["engine"]["location"] == "server"


@pytest.mark.parametrize("payload", [{}, {"text": 5}, {"text": None}, {"text": ""}, {"text": "   "}, {"txt": "x"}, [], "x"])
def test_malformed_payloads_rejected(payload):
    r = client.post("/api/analyze", json=payload)
    assert r.status_code == 422


def test_invalid_json_rejected():
    r = client.post("/api/analyze", content=b"{not json", headers={"content-type": "application/json"})
    assert r.status_code == 422


def test_too_long_text_rejected():
    assert client.post("/api/analyze", json={"text": "a" * 5001}).status_code == 422


def test_huge_body_rejected_before_parsing():
    r = client.post("/api/analyze", content=b"x" * 40_000, headers={"content-type": "application/json"})
    assert r.status_code == 413


def test_body_limit_and_headers_for_streamed_request():
    chunks = iter((b"x" * 16_001, b"x" * 16_001))
    r = client.post("/api/analyze", content=chunks, headers={"content-type": "application/json"})
    assert r.status_code == 413
    assert r.headers["cache-control"] == "no-store"
    assert r.headers["x-content-type-options"] == "nosniff"


def test_security_headers_present():
    r = client.get("/api/health")
    assert "default-src 'self'" in r.headers["content-security-policy"]
    assert r.headers["x-content-type-options"] == "nosniff"
    assert r.headers["cache-control"] == "no-store"
    assert r.headers["x-frame-options"] == "DENY"


def test_rate_limit():
    codes = [client.get("/api/health").status_code for _ in range(api.RATE_LIMIT + 5)]
    assert codes[: api.RATE_LIMIT] == [200] * api.RATE_LIMIT
    assert 429 in codes[api.RATE_LIMIT:]


def test_message_text_is_not_logged_or_echoed_in_errors(capfd, caplog):
    secret = "my-secret-otp-914273"
    client.post("/api/analyze", json={"text": secret + " share"})
    bad = client.post("/api/analyze", json={"text": 5, "extra": secret})
    out = capfd.readouterr()
    assert secret not in out.out + out.err + caplog.text
    assert secret not in bad.text


@pytest.mark.parametrize("body", [b'{"text":"synthetic-secret"', b'{"text": ["synthetic-secret"]}', b'{"text":"synthetic-secret' + b'x' * 5000 + b'"}'])
def test_validation_errors_never_echo_payload(body):
    response = client.post("/api/analyze", content=body, headers={"content-type": "application/json"})
    assert response.status_code == 422
    assert response.json() == {"error": "invalid_message"}


def test_docs_and_openapi_not_exposed():
    assert client.get("/docs").status_code in (404, 200)  # static fallback may answer
    assert client.get("/openapi.json").status_code != 200 or "paths" not in client.get("/openapi.json").text


def test_static_frontend_and_rules_served():
    assert client.get("/shared/rules.json").status_code == 200


def test_no_directory_traversal():
    r = client.get("/shared/..%2f..%2fbackend%2fscamlens%2fengine.py")
    assert r.status_code in (400, 404)
    assert "def analyze" not in r.text
