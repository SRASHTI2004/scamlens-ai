"""Regression floors on the labeled synthetic datasets, plus a freshness check on the JS parity fixture."""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "backend"))
sys.path.insert(0, str(ROOT / "eval"))
sys.path.insert(0, str(ROOT / "scripts"))

from run_eval import run  # noqa: E402
import dump_py  # noqa: E402


def test_dev_set_floor():
    m = run(ROOT / "data" / "eval_dev.json")["flag_medium_or_high"]
    assert m["recall"] >= 0.95 and m["false_positive_rate"] <= 0.05


def test_second_test_set_floor():
    """Unseen-at-tuning set. Floors are set below the measured result (0.90 recall / 0.05 FPR) to catch regressions only."""
    m = run(ROOT / "data" / "eval_test2.json")["flag_medium_or_high"]
    assert m["recall"] >= 0.85 and m["false_positive_rate"] <= 0.10


def test_no_legit_message_is_ever_high_risk():
    for f in ("eval_dev.json", "eval_test.json", "eval_test2.json"):
        for r in run(ROOT / "data" / f)["rows"]:
            if r["label"] == "legit":
                assert r["level"] != "high", (f, r["id"])


def test_datasets_are_well_formed_and_unique():
    ids = set()
    for f in ("eval_dev.json", "eval_test.json", "eval_test2.json"):
        for d in json.loads((ROOT / "data" / f).read_text(encoding="utf-8")):
            assert d["label"] in ("scam", "legit") and d["lang"] in ("en", "hi", "mixed") and d["text"].strip()
            assert d["id"] not in ids
            ids.add(d["id"])


def test_js_parity_fixture_is_current():
    fx = json.loads((ROOT / "frontend" / "tests" / "py_fixture.json").read_text(encoding="utf-8"))
    assert fx == dump_py.build(), "run: python scripts/dump_py.py"
