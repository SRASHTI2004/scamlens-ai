import json
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "backend"))
sys.path.insert(0, str(ROOT / "scripts"))

from scamlens import analyze, InputError  # noqa: E402
from scamlens.engine import MAX_CHARS, detect_language  # noqa: E402


def sig_ids(r):
    return {s["id"] for s in r["signals"]}


# ---------- normal / suspicious / legitimate-urgent ----------
def test_plain_friendly_message_is_low_and_never_safe():
    r = analyze("Lunch at 1? See you at the cafe.")
    assert r["risk"]["level"] == "low"
    assert "low_not_safe" in r["uncertainty"]
    assert "safe" not in json.dumps(r["risk"]).lower()


def test_upi_receive_money_trap_is_high():
    r = analyze("Refund pending. To receive money enter your UPI PIN in the collect request.")
    assert r["risk"]["level"] == "high"
    assert "collect_trap" in sig_ids(r)
    assert "upi_pin_only_to_pay" in r["actions"]


def test_kyc_block_with_lookalike_link_is_high():
    r = analyze("Dear SBI customer, your account will be blocked today. Update your KYC immediately: http://sbi-kyc-update.xyz/verify")
    assert r["risk"]["level"] == "high"
    assert {"kyc_lure", "account_threat", "brand_mismatch"} <= sig_ids(r)


def test_legit_urgent_wording_is_not_flagged():
    r = analyze("Urgent: your electricity meter reading visit is scheduled tomorrow between 10 am and 1 pm. Please keep access clear.")
    assert r["risk"]["level"] == "low"


def test_otp_notice_with_warning_is_low():
    r = analyze("123456 is your OTP for login to Flipkart. Valid for 10 minutes. Do not share this OTP with anyone.")
    assert r["risk"]["level"] == "low"
    assert "credential_request" not in sig_ids(r)


@pytest.mark.parametrize("text", [
    "Never share your OTP with anyone.",
    "Your bank will never ask for your OTP, PIN or password. If you receive such a request, do not share it and call 1930.",
    "Do not share this code with anyone, including Google staff. Code 482913 sent to your phone.",
])
def test_negated_credential_advice_is_not_a_request(text):
    assert "credential_request" not in sig_ids(analyze(text))


def test_credential_request_still_fires_after_do_not_worry():
    assert "credential_request" in sig_ids(analyze("Do not worry. Share OTP to get your refund."))


# ---------- languages ----------
def test_hindi_otp_request():
    r = analyze("अपना ओटीपी हमें बताएं ताकि आपका खाता सुरक्षित हो सके।")
    assert r["language"] == "hi"
    assert "credential_request" in sig_ids(r)


def test_hindi_otp_notice_not_flagged_as_request():
    r = analyze("आपका ओटीपी 482913 है। इसे किसी के साथ साझा न करें। 10 मिनट के लिए मान्य।")
    assert "credential_request" not in sig_ids(r)
    assert r["risk"]["level"] == "low"


def test_hinglish_detected_as_mixed_and_flagged():
    r = analyze("Sir apna OTP batao jaldi, aapka refund process ho raha hai.")
    assert r["language"] == "mixed"
    assert "credential_request" in sig_ids(r)
    assert "mixed_language" in r["uncertainty"]


def test_devanagari_plus_english_is_mixed():
    assert detect_language("आपका account block हो जाएगा please update") == "mixed"


# ---------- malformed / boundary input ----------
@pytest.mark.parametrize("bad", ["", "   ", "\n\t\r", None, 123, ["a"], {"a": 1}])
def test_invalid_input_rejected(bad):
    with pytest.raises(InputError):
        analyze(bad)


def test_length_limit_boundary():
    analyze("a" * MAX_CHARS)
    with pytest.raises(InputError):
        analyze("a" * (MAX_CHARS + 1))


def test_control_characters_and_null_bytes_are_handled():
    r = analyze("hello\x00 world\x07 share your otp")
    assert "credential_request" in sig_ids(r)


def test_emoji_and_unicode_offsets_slice_back_correctly():
    text = "😀😀 Please share your OTP now 😀"
    r = analyze(text)
    h = next(x for x in r["highlights"] if x["signal"] == "credential_request")
    assert "".join(list(text)[h["start"]:h["end"]]).lower() == "share your otp"


def test_pathological_input_is_fast():
    import time
    t = time.perf_counter()
    analyze(("a " * 1800) + "https://" + "a." * 500 + "com")
    analyze("pay " * 1200)
    analyze("!" * MAX_CHARS)
    assert time.perf_counter() - t < 3.0


# ---------- links are static analysis only ----------
def test_links_are_never_fetched(monkeypatch):
    import socket
    def boom(*a, **k):
        raise AssertionError("network access attempted")
    monkeypatch.setattr(socket, "getaddrinfo", boom)
    monkeypatch.setattr(socket.socket, "connect", boom)
    r = analyze("Verify now http://192.168.4.20/paytm/verify and bit.ly/abc and https://sbi-login.top")
    assert {"ip_host", "shortener"} <= {f for u in r["urls"] for f in u["flags"]}


def test_official_domain_gets_no_brand_mismatch():
    r = analyze("Your SBI statement is ready at https://www.sbi.co.in/statements")
    assert "brand_mismatch" not in sig_ids(r)
    assert "brand_link_mismatch" not in sig_ids(r)


def test_brand_as_subdomain_of_other_site_is_flagged():
    r = analyze("Visit https://www.sbi.co.in.secure-login.xyz to review.")
    assert "brand_mismatch" in sig_ids(r)


def test_typosquat_and_leet_brand():
    assert "brand_mismatch" in sig_ids(analyze("Verify at http://amaz0n-support.shop/login"))


def test_email_address_not_treated_as_link():
    r = analyze("Mail abc@gmail.com for details")
    assert r["urls"] == []


def test_prices_and_abbreviations_not_treated_as_links():
    assert analyze("Rs.500 paid. A.M. meeting. v1.2.3 released.")["urls"] == []


def test_message_names_brand_but_link_elsewhere():
    r = analyze("Your Paytm cashback is ready: https://rewards-claim.site/go")
    assert "brand_link_mismatch" in sig_ids(r)


# ---------- privacy ----------
def test_sensitive_number_notice():
    assert analyze("my card 4111111111111111 was used")["privacy"]["sensitive_number"] is True
    assert analyze("order 12345 shipped")["privacy"]["sensitive_number"] is False


def test_engine_has_no_storage_or_logging_calls():
    src = (ROOT / "backend" / "scamlens" / "engine.py").read_text(encoding="utf-8")
    for banned in ("open(", "sqlite", "logging", "print(", "requests", "urllib.request", "httpx", "socket"):
        assert banned not in src, banned


# ---------- score properties ----------
def test_score_is_monotonic_when_adding_evidence():
    base = analyze("Please update your KYC")["risk"]["score"]
    more = analyze("Please update your KYC immediately or your account will be blocked today")["risk"]["score"]
    assert more >= base


def test_hard_signals_are_not_reduced_by_reassuring_text():
    r = analyze("Never share your OTP. Visit your nearest branch. Share OTP to receive refund via collect request approve and enter PIN to receive money.")
    assert "collect_trap" in sig_ids(r)
    assert r["risk"]["level"] in ("medium", "high")
