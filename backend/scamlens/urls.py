"""Static link analysis. Links are only parsed as text: never fetched, resolved or opened."""
from __future__ import annotations

import re

_TRAIL = ".,;:!?)]}'\"।"


def build_url_regex(rules: dict) -> re.Pattern:
    tlds = "|".join(sorted(rules["url"]["bare_tlds"], key=len, reverse=True))
    scheme = r"(?:https?://|www\.)[^\s<>\"']+"
    bare = r"(?<![@\w.-])(?:[a-z0-9][a-z0-9-]*\.)+(?:" + tlds + r")(?![\w-])(?:[/:?#][^\s<>\"']*)?"
    return re.compile(scheme + "|" + bare, re.I | re.A)


def extract_urls(text: str, rx: re.Pattern) -> list[dict]:
    found = []
    for m in rx.finditer(text):
        raw = m.group(0)
        stripped = raw.rstrip(_TRAIL)
        if not stripped:
            continue
        found.append({"raw": stripped, "start": m.start(), "end": m.start() + len(stripped)})
    return found


def parse_url(raw: str) -> dict:
    s = re.sub(r"^[a-z][a-z0-9+.-]*://", "", raw, flags=re.I)
    scheme_https = raw.lower().startswith("https://")
    scheme_http = raw.lower().startswith("http://")
    cut = len(s)
    for ch in "/?#":
        i = s.find(ch)
        if i != -1:
            cut = min(cut, i)
    authority, rest = s[:cut], s[cut:]
    has_at = "@" in authority
    hostport = authority.split("@")[-1]
    host = re.sub(r":\d*$", "", hostport).lower().rstrip(".")
    return {"host": host, "path": rest, "https": scheme_https, "http": scheme_http, "has_at": has_at}


def registrable(host: str, markers: list[str]) -> str:
    labels = host.split(".")
    if len(labels) <= 2:
        return host
    if len(labels[-1]) == 2 and labels[-2] in markers:
        return ".".join(labels[-3:])
    return ".".join(labels[-2:])


def is_official(host: str, official: list[str]) -> bool:
    return any(host == d or host.endswith("." + d) for d in official)


def _lev(a: str, b: str) -> int:
    prev = list(range(len(b) + 1))
    for i, ca in enumerate(a, 1):
        cur = [i]
        for j, cb in enumerate(b, 1):
            cur.append(min(prev[j] + 1, cur[j - 1] + 1, prev[j - 1] + (ca != cb)))
        prev = cur
    return prev[-1]


_LEET = str.maketrans({"0": "o", "1": "l", "3": "e", "5": "s", "4": "a", "@": "a"})


def _normalize_token(t: str) -> str:
    return t.translate(_LEET).replace("rn", "m").replace("vv", "w")


def brand_hits(host: str, rules: dict) -> list[str]:
    """Brand ids imitated by this host (contains or closely resembles a brand token, but not official)."""
    out = []
    tokens = [t for t in re.split(r"[.-]", host) if t]
    for bid, b in rules["url"]["brands"].items():
        if is_official(host, b["official"]):
            continue
        for t in tokens:
            tn = _normalize_token(t)
            if t == bid or tn == bid or t.startswith(bid) and len(bid) >= 4 and t[len(bid):].isdigit():
                out.append(bid)
                break
            if len(bid) >= 5 and len(tn) >= 5 and _lev(tn, bid) == 1:
                out.append(bid)
                break
    return out


def analyze_url(item: dict, rules: dict) -> dict:
    cfg = rules["url"]
    p = parse_url(item["raw"])
    host = p["host"]
    flags: list[str] = []
    if re.fullmatch(r"\d{1,3}(\.\d{1,3}){3}", host):
        flags.append("ip_host")
    if p["has_at"]:
        flags.append("at_sign")
    if "xn--" in host or re.search(r"[^\x00-\x7f]", host):
        flags.append("punycode")
    reg = registrable(host, cfg["second_level_markers"])
    if reg in cfg["shorteners"]:
        flags.append("shortener")
    tld = host.rsplit(".", 1)[-1] if "." in host else ""
    if tld in cfg["risky_tlds"]:
        flags.append("risky_tld")
    if host.count("-") >= 3:
        flags.append("many_hyphens")
    if len(host.split(".")) >= 5 or (len(host.split(".")) >= 4 and reg == ".".join(host.split(".")[-2:])):
        flags.append("deep_subdomain")
    if p["http"]:
        flags.append("no_https")
    host_tokens = re.split(r"[.-]", host)
    if any(k in host_tokens for k in cfg["keywords"]):
        flags.append("keyword_host")
    if len(item["raw"]) > 100:
        flags.append("long_url")
    hits = brand_hits(host, rules)
    if hits:
        flags.append("brand_mismatch")
    official_for = [bid for bid, b in cfg["brands"].items() if is_official(host, b["official"])]
    return {"raw": item["raw"], "start": item["start"], "end": item["end"], "host": host,
            "flags": flags, "brand_hits": hits, "official_for": official_for}


def mentioned_brands(text: str, rules: dict) -> list[str]:
    low = text.lower()
    out = []
    for bid, b in rules["url"]["brands"].items():
        for name in b["names"]:
            if re.search(r"(?<![a-z0-9])" + re.escape(name) + r"(?![a-z0-9])", low, re.A):
                out.append(bid)
                break
    return out
