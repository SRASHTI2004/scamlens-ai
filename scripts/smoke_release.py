"""Smoke the actual loopback server and the static project-path build."""
import json
import os
import re
import socket
import subprocess
import sys
import time
from contextlib import contextmanager
from http.client import HTTPConnection
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

@contextmanager
def server(*command):
    with socket.socket() as listener:
        listener.bind(("127.0.0.1", 0))
        port = listener.getsockname()[1]
    process = subprocess.Popen(
        [sys.executable, "-m", *command, str(port)], cwd=ROOT,
        creationflags=subprocess.CREATE_NO_WINDOW if os.name == "nt" else 0,
    )
    try:
        for _ in range(60):
            try:
                with socket.create_connection(("127.0.0.1", port), timeout=0.2):
                    break
            except OSError:
                if process.poll() is not None:
                    raise RuntimeError("Smoke-test server exited")
                time.sleep(0.1)
        else:
            raise TimeoutError("Smoke-test server did not start")
        yield port
    finally:
        process.terminate()
        process.wait(timeout=10)

def read(port, path, payload=None):
    conn = HTTPConnection("127.0.0.1", port, timeout=4)
    try:
        if payload is None:
            conn.request("GET", path)
        else:
            conn.request("POST", path, json.dumps(payload, ensure_ascii=False).encode("utf-8"),
                         {"Content-Type": "application/json"})
        response = conn.getresponse()
        return response.status, response.read()
    finally:
        conn.close()

def smoke_api():
    with server("uvicorn", "scamlens.api:app", "--app-dir", "backend",
                "--host", "127.0.0.1", "--no-access-log", "--port") as port:
        status, raw = read(port, "/api/health")
        assert status == 200 and json.loads(raw)["engine"] == "scamlens-rules"
        assert b"ScamLens" in read(port, "/")[1]
        samples = json.loads((ROOT / "frontend/data/samples.json").read_text(encoding="utf-8"))
        expected = {
            "refund": {"high"}, "hindi_otp": {"high"}, "hinglish": {"medium", "high"},
            "kyc": {"high"}, "legit_otp": {"low"}, "legit_urgent": {"low"},
        }
        for sample in samples:
            if sample["id"] not in expected:
                continue
            text = sample["text"]
            status, raw = read(port, "/api/analyze", {"text": text})
            result = json.loads(raw)
            assert status == 200 and result["risk"]["level"] in expected[sample["id"]]
            assert result["engine"]["location"] == "server"
            assert result["actions"] and result["uncertainty"]
            if "low" not in expected[sample["id"]]:
                assert result["highlights"] and all(s["why"]["en"] and s["why"]["hi"] for s in result["signals"])
            if sample["id"] == "kyc":
                assert result["urls"] and result["urls"][0]["flags"]
            print(f'HTTP sample {sample["id"]}: {result["risk"]["level"]}')
        for invalid in ("", "   ", None, 7, "x" * 5001):
            status, body = read(port, "/api/analyze", {"text": invalid})
            assert status == 422 and json.loads(body) == {"error": "invalid_message"}
        assert read(port, "/api/analyze", {"text": "x" * 5000})[0] == 200
        assert read(port, "/api/analyze", {"text": "x" * 40_000})[0] == 413
        print("HTTP validation: blank, type, 5,000/5,001 characters and body cap verified")

def smoke_static():
    subprocess.run([sys.executable, "scripts/build_static.py"], cwd=ROOT, check=True)
    with server("http.server", "--bind", "127.0.0.1", "--directory", "dist") as port:
        base = "/scamlens/"
        status, index = read(port, base)
        assert status == 200 and b'data-mode="browser"' in index
        assets = re.findall(rb'(?:src|href)="\./([^"]+)"', index)
        assets.extend(path.encode() for path in (
            "sw.js", "js/engine.js", "js/render.js", "js/i18n.js",
            "shared/rules.json", "data/samples.json", "data/simulations.json",
            "data/eval_summary.json",
        ))
        for asset in assets:
            status, body = read(port, base + asset.decode())
            assert status == 200 and body, asset
        assert read(port, base + "api/health")[0] == 404
        assert read(port, base + "tests/py_fixture.json")[0] == 404
        print(f"Static preview: {len(assets)} assets served under {base}")

if __name__ == "__main__":
    smoke_api()
    smoke_static()
