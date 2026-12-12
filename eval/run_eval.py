"""Evaluate the rules engine on a labeled synthetic dataset.

Usage: python eval/run_eval.py data/eval_dev.json [--out eval/results_dev.json] [--quiet]

Positive class = 'scam'. A message is 'flagged' when level is medium or high.
'high-only' reports the stricter setting (only level == high counts as flagged).
"""
import argparse
import json
import sys
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "backend"))
from scamlens import analyze  # noqa: E402


def metrics(rows, flagged_levels):
    tp = sum(1 for r in rows if r["label"] == "scam" and r["level"] in flagged_levels)
    fn = sum(1 for r in rows if r["label"] == "scam" and r["level"] not in flagged_levels)
    fp = sum(1 for r in rows if r["label"] == "legit" and r["level"] in flagged_levels)
    tn = sum(1 for r in rows if r["label"] == "legit" and r["level"] not in flagged_levels)
    prec = tp / (tp + fp) if tp + fp else None
    rec = tp / (tp + fn) if tp + fn else None
    fpr = fp / (fp + tn) if fp + tn else None
    acc = (tp + tn) / len(rows) if rows else None
    return {"n": len(rows), "tp": tp, "fn": fn, "fp": fp, "tn": tn,
            "precision": prec, "recall": rec, "false_positive_rate": fpr, "accuracy": acc}


def run(path: Path):
    data = json.loads(path.read_text(encoding="utf-8"))
    rows = []
    for d in data:
        res = analyze(d["text"])
        rows.append({"id": d["id"], "label": d["label"], "lang": d["lang"], "note": d.get("note", ""),
                     "level": res["risk"]["level"], "score": res["risk"]["score"],
                     "signals": [s["id"] for s in res["signals"]], "text": d["text"]})
    out = {"dataset": str(path.name), "n": len(rows),
           "flag_medium_or_high": metrics(rows, {"medium", "high"}),
           "flag_high_only": metrics(rows, {"high"}),
           "by_language": {}, "errors": []}
    by = defaultdict(list)
    for r in rows:
        by[r["lang"]].append(r)
    for k, v in sorted(by.items()):
        out["by_language"][k] = metrics(v, {"medium", "high"})
    for r in rows:
        flagged = r["level"] in {"medium", "high"}
        if (r["label"] == "scam" and not flagged) or (r["label"] == "legit" and flagged):
            out["errors"].append({"id": r["id"], "label": r["label"], "level": r["level"], "score": r["score"],
                                  "signals": r["signals"], "text": r["text"]})
    out["rows"] = rows
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("dataset")
    ap.add_argument("--out")
    ap.add_argument("--quiet", action="store_true")
    a = ap.parse_args()
    res = run(Path(a.dataset))
    if a.out:
        Path(a.out).write_text(json.dumps(res, ensure_ascii=False, indent=2), encoding="utf-8")
    if not a.quiet:
        for k in ("flag_medium_or_high", "flag_high_only"):
            print(k, json.dumps(res[k]))
        for lang, m in res["by_language"].items():
            print("lang", lang, json.dumps(m))
        print("ERRORS:")
        for e in res["errors"]:
            print(f"  {e['id']} label={e['label']} level={e['level']} score={e['score']} signals={e['signals']}")
            print("     ", e["text"][:110])


if __name__ == "__main__":
    main()
