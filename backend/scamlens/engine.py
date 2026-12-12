"""ScamLens analysis engine.

Deterministic, transparent, rule-based analysis. There is no machine-learning model here.
Rules live in shared/rules.json and are shared with the browser fallback engine
(frontend/js/engine.js) so both produce the same output.

The engine never returns a 'safe' verdict. The lowest level is 'low' meaning
'no strong warning signs found', which is not a guarantee.
"""
from __future__ import annotations

import json
import math
import re
from functools import lru_cache
from pathlib import Path

from . import urls as U

MAX_CHARS = 5000
RULES_PATH = Path(__file__).resolve().parents[2] / "shared" / "rules.json"
_FLAGS = re.I | re.A

_HINGLISH = {
    "aap", "apna", "apka", "aapka", "apki", "karo", "karein", "kar", "bhej", "bhejo", "bata", "batao", "nahi", "abhi",
    "turant", "jaldi", "paisa", "paise", "khata", "band", "hai", "hain", "mein", "liye", "ko", "ka", "ki", "se",
    "jayega", "kiya", "karna", "dena", "wala", "naya", "mera", "tumhara", "aapko",
}


class InputError(ValueError):
    """Raised for input the engine refuses to analyse."""


@lru_cache(maxsize=1)
def load_rules() -> dict:
    return json.loads(RULES_PATH.read_text(encoding="utf-8"))


@lru_cache(maxsize=1)
def _compiled() -> dict:
    r = load_rules()
    return {
        "signals": [(s, [re.compile(p, _FLAGS) for p in s["patterns"]]) for s in r["signals"]],
        "mitigators": [(m, [re.compile(p, _FLAGS) for p in m["patterns"]]) for m in r["mitigators"]],
        "neg_before": re.compile(r["negation_before"], _FLAGS),
        "neg_inside": re.compile(r["negation_inside"], _FLAGS),
        "url": U.build_url_regex(r),
    }


def engine_version() -> str:
    return load_rules()["version"]


def detect_language(text: str) -> str:
    deva = sum(1 for c in text if "\u0900" <= c <= "\u097f")
    latin = sum(1 for c in text if c.isascii() and c.isalpha())
    if deva + latin < 3:
        return "unknown"
    if deva and latin and deva >= 3 and latin >= 8:
        return "mixed"
    if deva > latin:
        return "hi"
    words = re.findall(r"[a-z]+", text.lower())
    if sum(1 for w in words if w in _HINGLISH) >= 3:
        return "mixed"
    return "en"


def validate(text) -> str:
    if not isinstance(text, str):
        raise InputError("text must be a string")
    if len(text) > MAX_CHARS:
        raise InputError(f"text is longer than {MAX_CHARS} characters")
    cleaned = re.sub(r"[\x00-\x08\x0b\x0c\x0e-\x1f\x7f]", " ", text)
    if not cleaned.strip():
        raise InputError("text is empty")
    return cleaned


def _noisy_or(weights: list[float]) -> float:
    p = 1.0
    for w in weights:
        p *= 1.0 - w
    return 1.0 - p


def analyze(text: str) -> dict:
    text = validate(text)
    rules, comp = load_rules(), _compiled()
    flat = re.sub(r"[\r\n\t]", " ", text)  # same length, so offsets stay valid

    # --- links (parsed first: official-link evidence feeds mitigation) ---
    parsed = [U.analyze_url(u, rules) for u in U.extract_urls(flat, comp["url"])]
    brands_in_text = U.mentioned_brands(flat, rules)

    # --- mitigators ---
    mits = []
    for m, pats in comp["mitigators"]:
        if m.get("special") == "official_link":
            if parsed and brands_in_text and all(any(b in u["official_for"] for b in brands_in_text) for u in parsed):
                mits.append(m)
        elif any(p.search(flat) for p in pats):
            mits.append(m)
    mitigation = min(rules["max_mitigation"], 1 - _prod([1 - m["reduction"] for m in mits]))

    # --- text signals ---
    fired = []
    for s, pats in comp["signals"]:
        spans = []
        for p in pats:
            for m in p.finditer(flat):
                if m.end() == m.start():
                    continue
                if s["negatable"]:
                    before = flat[max(0, m.start() - 40): m.start()]
                    if comp["neg_before"].search(before) or comp["neg_inside"].search(m.group(0)):
                        continue
                spans.append({"start": m.start(), "end": m.end()})
        if spans:
            w = s["weight"] if s["hard"] else s["weight"] * (1 - mitigation)
            fired.append({
                "id": s["id"], "category": s["category"], "kind": "text", "hard": s["hard"],
                "weight": w, "base_weight": s["weight"],
                "label": s["label"], "why": s["why"], "spans": _merge(spans),
            })

    # --- links ---
    flag_defs = rules["url"]["flags"]
    link_signals: dict[str, dict] = {}
    for u in parsed:
        flags = list(u["flags"])
        if brands_in_text and not any(b in u["official_for"] for b in brands_in_text) and "brand_mismatch" not in flags:
            flags.append("brand_link_mismatch")
        u["flags"] = flags
        for f in flags:
            d = flag_defs[f]
            w = d["weight"] if d["hard"] else d["weight"] * (1 - mitigation)
            cur = link_signals.get(f)
            if cur is None:
                link_signals[f] = {
                    "id": f, "category": "link", "kind": "link", "hard": d["hard"], "weight": w,
                    "base_weight": d["weight"], "label": d["label"], "why": d["why"],
                    "spans": [{"start": u["start"], "end": u["end"]}],
                }
            else:
                cur["spans"].append({"start": u["start"], "end": u["end"]})
    signals = fired + list(link_signals.values())

    # --- score ---
    p = _noisy_or([s["weight"] for s in signals])
    score = int(math.floor(p * 100 + 0.5))  # round half up, identical to the JS engine
    level = "high" if p >= rules["thresholds"]["high"] else "medium" if p >= rules["thresholds"]["medium"] else "low"

    lang = detect_language(flat)
    cats = sorted({s["category"] for s in signals})
    hard_n = sum(1 for s in signals if s["hard"])
    confidence = "moderate"
    if len(flat.strip()) < 25 or lang == "unknown":
        confidence = "limited"
    elif level != "low" and (len(cats) >= 3 or hard_n >= 2):
        confidence = "higher"

    uncertainty = ["no_sender_check", "links_not_opened"]
    if len(flat.strip()) < 25:
        uncertainty.append("short_text")
    if lang == "mixed":
        uncertainty.append("mixed_language")
    if lang == "unknown":
        uncertainty.append("unknown_language")
    if level == "low":
        uncertainty.append("low_not_safe")
    if mits:
        uncertainty.append("mitigated")

    highlights = [
        {"start": sp["start"], "end": sp["end"], "category": s["category"], "signal": s["id"]}
        for s in signals for sp in s["spans"]
    ]
    highlights.sort(key=lambda h: (h["start"], -(h["end"] - h["start"])))

    return {
        "engine": {"name": "scamlens-rules", "version": rules["version"], "kind": "deterministic-rules", "location": "server"},
        "language": lang,
        "risk": {"level": level, "score": score},
        "confidence": confidence,
        "signals": signals,
        "mitigators": [{"id": m["id"], "label": m["label"], "why": m["why"]} for m in mits],
        "urls": [{k: u[k] for k in ("raw", "start", "end", "host", "flags", "official_for")} for u in parsed],
        "highlights": highlights,
        "categories": cats,
        "uncertainty": uncertainty,
        "actions": _actions(signals, parsed, level),
        "privacy": {"sensitive_number": bool(re.search(r"(?<!\d)\d{12,19}(?!\d)", flat))},
    }


def _prod(xs):
    r = 1.0
    for x in xs:
        r *= x
    return r


def _merge(spans: list[dict]) -> list[dict]:
    out: list[dict] = []
    for s in sorted(spans, key=lambda x: (x["start"], x["end"])):
        if out and s["start"] <= out[-1]["end"]:
            out[-1]["end"] = max(out[-1]["end"], s["end"])
        else:
            out.append(dict(s))
    return out


def _actions(signals, parsed, level) -> list[str]:
    ids = {s["id"] for s in signals}
    acts: list[str] = []
    if "credential_request" in ids:
        acts.append("never_share_secret")
    if "collect_trap" in ids:
        acts.append("upi_pin_only_to_pay")
    if "authority_threat" in ids:
        acts.append("no_digital_arrest")
    if ids & {"remote_access", "apk_install"}:
        acts.append("no_install_apps")
    if parsed:
        acts.append("dont_open_link")
    if ids & {"relative_in_need"}:
        acts.append("call_relative")
    if level != "low":
        acts += ["verify_official", "dont_pay_now", "report_1930"]
    else:
        acts += ["verify_official", "stay_alert"]
    seen, out = set(), []
    for a in acts:
        if a not in seen:
            seen.add(a)
            out.append(a)
    return out
