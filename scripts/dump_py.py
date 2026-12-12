"""Writes frontend/tests/py_fixture.json: Python engine outputs for every dataset and edge case.
The Node parity test compares the JS engine against this file; pytest checks it is not stale.
Usage: python scripts/dump_py.py
"""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "backend"))
from scamlens import analyze  # noqa: E402


def cases():
    out = []
    for f in ("eval_dev.json", "eval_test.json", "eval_test2.json"):
        out += [d["text"] for d in json.loads((ROOT / "data" / f).read_text(encoding="utf-8"))]
    out += json.loads((ROOT / "data" / "parity_edge.json").read_text(encoding="utf-8"))
    return out


def project(r):
    return {
        "level": r["risk"]["level"], "score": r["risk"]["score"], "language": r["language"], "confidence": r["confidence"],
        "signals": [s["id"] for s in r["signals"]], "highlights": r["highlights"],
        "urls": [{"host": u["host"], "flags": u["flags"], "start": u["start"], "end": u["end"]} for u in r["urls"]],
        "mitigators": [m["id"] for m in r["mitigators"]], "actions": r["actions"], "uncertainty": r["uncertainty"],
    }


def build():
    return [{"text": t, "result": project(analyze(t))} for t in cases()]


if __name__ == "__main__":
    (ROOT / "frontend" / "tests" / "py_fixture.json").write_text(json.dumps(build(), ensure_ascii=False), encoding="utf-8")
    print("fixture written")