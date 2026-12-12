"""Regenerates eval/results_*.json and frontend/data/eval_summary.json from the current rules.

The v0.1 held-out result is a frozen file produced before any rule was changed in response to that set.
Usage: python scripts/build_eval_summary.py
"""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "backend"))
sys.path.insert(0, str(ROOT / "eval"))
from run_eval import run  # noqa: E402
from scamlens.engine import engine_version  # noqa: E402

ver = engine_version()
sets = [
    # (id, file, rules version, note_en, note_hi, independent)
    ("test_v01", None, "0.1.0", "Held-out when written. Rules had not been changed in response to it.", "लिखते समय अनदेखा सेट। नियम इसके आधार पर बदले नहीं गए थे।", True),
    ("dev", "eval_dev.json", ver, "Used while writing the rules. Not independent, so it overstates quality.", "नियम लिखते समय इस्तेमाल हुआ। स्वतंत्र नहीं, इसलिए गुणवत्ता बढ़ा-चढ़ाकर दिखाता है।", False),
    ("test_v02", "eval_test.json", ver, "Rules were then fixed using this set's errors. Not independent any more.", "फिर इसकी गलतियों से नियम सुधारे गए। अब स्वतंत्र नहीं।", False),
    ("test2", "eval_test2.json", ver, "Developer-written synthetic holdout. No rules were tuned on its reported errors.", "डेवलपर का बनाया कृत्रिम परीक्षण सेट। इसकी गलतियों से नियम नहीं बदले गए।", True),
]
NAMES = {
    "test_v01": {"en": "Test set A, first run", "hi": "परीक्षण सेट A, पहली बार"},
    "dev": {"en": "Dev set (used to write rules)", "hi": "डेव सेट (नियम लिखने में प्रयुक्त)"},
    "test_v02": {"en": "Test set A, after fixes", "hi": "परीक्षण सेट A, सुधार के बाद"},
    "test2": {"en": "Test set B, held out", "hi": "परीक्षण सेट B, अनदेखा"},
}
out = []
for sid, fname, v, en, hi, indep in sets:
    if fname is None:
        res = json.loads((ROOT / "eval" / "results_test_v0.1.json").read_text(encoding="utf-8"))
    else:
        res = run(ROOT / "data" / fname)
        (ROOT / "eval" / f"results_{sid}.json").write_text(json.dumps(res, ensure_ascii=False, indent=2), encoding="utf-8")
    m = res["flag_medium_or_high"]
    h = res["flag_high_only"]
    out.append({
        "name": NAMES[sid],
        "id": sid, "dataset": res["dataset"], "rules_version": v, "n": res["n"],
        "scams": m["tp"] + m["fn"], "legit": m["fp"] + m["tn"],
        "recall": m["recall"], "false_positive_rate": m["false_positive_rate"], "precision": m["precision"], "accuracy": m["accuracy"],
        "tp": m["tp"], "fn": m["fn"], "fp": m["fp"], "tn": m["tn"],
        "high_only_recall": h["recall"], "high_only_fpr": h["false_positive_rate"],
        "independent": indep, "note": {"en": en, "hi": hi},
        "errors": [{"id": e["id"], "label": e["label"], "level": e["level"]} for e in res["errors"]],
    })
(ROOT / "frontend" / "data" / "eval_summary.json").write_text(json.dumps(out, ensure_ascii=False, indent=2), encoding="utf-8")
for o in out:
    print(f'{o["id"]:9s} rules {o["rules_version"]:6s} n={o["n"]:3d} recall={o["recall"]:.2f} fpr={o["false_positive_rate"]:.2f} acc={o["accuracy"]:.2f} independent={o["independent"]}')
