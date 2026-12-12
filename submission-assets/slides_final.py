# Slide content for the final deck. Executed by build_pptx.py (shares its namespace: Slide, para, colours, pic support).
import json as _json

ROOT = pathlib.Path(__file__).resolve().parents[1]
SHOTS = ROOT / "docs" / "screenshots"
EV = {d["id"]: d for d in _json.loads((ROOT / "frontend" / "data" / "eval_summary.json").read_text(encoding="utf-8"))}
pct = lambda x: f"{round(x * 100)}%"

slides = []

# 1 Title
s = Slide(); slides.append(s)
s.box(0, 0, 0.35, 7.5, TEAL, name="Side band")
s.box(0.9, 1.0, 7, 0.5, None, [para("SNOW CODE 2026  |  CYBERSECURITY & DEEPFAKES TRACK", 15, True, TEAL, space=0)], name="Kicker")
s.title_at("ScamLens", 0.9, 1.5, 7.2, 1.3, 60)
s.box(0.9, 2.9, 7.0, 1.6, None, [
    para("Think before you pay.", 30, True, TEAL, space=0),
    para("An explainable, privacy-first scam checker for Indian digital-payment users, in English and Hindi.", 19, False, WHITE)], name="Tagline")
s.box(0.9, 5.1, 7.0, 1.5, None, [
    para("Team NeuralNova  |  Srashti Choudhary (solo)  |  GitHub: SRASHTI2004", 15, False, MUTED, space=0),
    para("Working local prototype  |  83 automated tests passing  |  evaluated on synthetic messages only", 14, False, AMBER)], name="Team")
s.pic(SHOTS / "02-high-risk-desktop.png", 8.3, 0.6, 4.5, 6.2, "Screenshot: high-risk result")

# 2 Problem
s = Slide("The problem: scams win in the seconds before a payment"); slides.append(s)
s.box(0.6, 1.6, 4.3, 2.4, PANEL, [
    para("Rs 22,845 crore", 38, True, RED, space=0),
    para("reported lost to cyber financial fraud in India in 2024, up 206% from Rs 7,465 crore in 2023", 15, False, WHITE)], name="Stat 1", anchor="ctr")
s.box(5.1, 1.6, 3.6, 2.4, PANEL, [
    para("36 lakh+", 38, True, AMBER, space=0),
    para("financial cyber-fraud complaints received in 2024", 15, False, WHITE)], name="Stat 2", anchor="ctr")
s.box(8.9, 1.6, 3.8, 2.4, PANEL, [
    para("Source", 14, True, TEAL, space=0),
    para("Ministry of Home Affairs reply in the Lok Sabha (July 2025), as reported by Times of India and Economic Times. Reported complaint amounts, not audited losses.", 12, False, MUTED)], name="Source", anchor="ctr")
s.card(0.6, 4.3, 6.0, 2.5, "What people receive", [
    "'KYC expired, account blocked today' with a look-alike link",
    "'Enter your UPI PIN to receive the refund'",
    "Fake police or CBI 'digital arrest' calls and chats"], RED)
s.card(6.8, 4.3, 5.9, 2.5, "Why existing warnings fall short", [
    "Most say 'suspicious' without saying which words, or why",
    "Little help in Hindi or Hinglish",
    "Some send the links you receive to a cloud service to check"], AMBER)

# 3 Solution
s = Slide("Solution: paste, see why, act safely"); slides.append(s)
s.card(0.6, 1.6, 5.6, 1.6, "1. Paste", ["SMS, WhatsApp or email text, or a link", "English, Hindi or Hinglish"], TEAL, size=14)
s.card(0.6, 3.35, 5.6, 1.75, "2. See exactly why", ["Risk level with an uncertainty band", "Risky phrases marked in the message", "A plain reason for every warning"], AMBER, size=14)
s.card(0.6, 5.25, 5.6, 1.55, "3. Act safely", ["Steps matched to the scam type", "1930, cybercrime.gov.in, Sanchar Saathi"], RED, size=14)
s.pic(SHOTS / "05-link-risk.png", 6.5, 1.6, 6.2, 4.6, "Screenshot: KYC message with look-alike link")
s.box(6.5, 6.3, 6.2, 0.55, None, [para("Real screenshot. The lowest result reads 'No strong warning signs found' and never 'safe'.", 13, False, MUTED, space=0)], name="Caption")

# 4 Journey screenshots
s = Slide("Working product: one journey, three outcomes"); slides.append(s)
for i, (img, cap, sub) in enumerate([
        ("02-high-risk-desktop.png", "UPI 'receive money' trap", "Strong warning signs. First step: a UPI PIN is only for paying."),
        ("03-hindi-desktop.png", "Hindi message, Hindi interface", "Fake KYC deadline plus an OTP request, explained in Hindi."),
        ("04-genuine-urgent.png", "Urgent but genuine notice", "No strong signs. Still says it is not a guarantee.")]):
    x = 0.6 + i * 4.1
    s.pic(SHOTS / img, x, 1.6, 3.9, 3.9, "Screenshot: " + cap)
    s.box(x, 5.6, 3.9, 1.3, None, [para(cap, 16, True, [RED, AMBER, TEAL][i], space=0), para(sub, 13, False, WHITE)], name="Caption")

# 5 Learning + mobile + transparency
s = Slide("Practice mode, mobile layout and transparency"); slides.append(s)
s.pic(SHOTS / "08-practice-feedback.png", 0.6, 1.6, 5.0, 3.8, "Screenshot: practice feedback")
s.pic(SHOTS / "06-mobile-result.png", 5.85, 1.6, 2.1, 5.2, "Screenshot: narrow-screen result")
s.pic(SHOTS / "09-about-evaluation.png", 8.2, 1.6, 4.5, 3.8, "Screenshot: how it works and evaluation")
s.box(0.6, 5.5, 5.0, 1.4, None, [para("Practice: 3 bilingual scenarios", 16, True, TEAL, space=0), para("Branching choices with feedback on why a choice is risky.", 13)], name="Caption")
s.box(8.2, 5.5, 4.5, 1.4, None, [para("How it works", 16, True, TEAL, space=0), para("States there is no AI model, the privacy rules, the limits, and the measured results.", 13)], name="Caption")

# 6 Innovations
s = Slide("Key innovations and differentiation"); slides.append(s)
s.card(0.6, 1.6, 6.0, 2.5, "Explainable by design", [
    "Every warning traces to the exact words that caused it",
    "Strong vs supporting signs; uncertainty shown as a band",
    "Reassuring wording lowers weak signals only, never strong ones"], TEAL, size=14)
s.card(6.8, 1.6, 5.9, 2.5, "Built for Indian UPI scams", [
    "24 signals: UPI collect / QR / PIN-to-receive traps, KYC, digital arrest, APK and remote-access apps, fake challans",
    "English, Hindi and Hinglish input; full Hindi interface"], AMBER, size=14)
s.card(0.6, 4.3, 6.0, 2.5, "Private and offline", [
    "Links are read as text: never opened, resolved or uploaded",
    "Runs locally; the same rules run in the browser if the server is down",
    "Stores and logs nothing; never asks for an OTP or PIN"], TEAL, size=14)
s.card(6.8, 4.3, 5.9, 2.5, "Compared with existing tools", [
    "Google Messages checks links by uploading them to Google; ScamLens never uploads links",
    "Pixel Scam Detection lists no Hindi in its help page",
    "Detection quality versus these tools was not measured"], RED, size=13)

# 7 Architecture
s = Slide("Architecture (built)"); slides.append(s)
s.box(0.6, 1.7, 2.6, 1.6, PANEL, [para("Browser UI", 18, True, TEAL, space=0), para("Vanilla JS, EN/HI, strict CSP", 13)], name="UI", line=TEAL)
s.box(3.4, 2.3, 0.35, 0.4, MUTED, geom="rightArrow", name="Arrow")
s.box(3.95, 1.7, 2.6, 1.6, PANEL, [para("FastAPI", 18, True, TEAL, space=0), para("Size caps, rate limit, no logging", 13)], name="API", line=TEAL)
s.box(6.75, 2.3, 0.35, 0.4, MUTED, geom="rightArrow", name="Arrow")
s.box(7.3, 1.7, 2.6, 1.6, PANEL, [para("Rules engine", 18, True, AMBER, space=0), para("Regex signals, link parser, noisy-OR", 13)], name="Engine", line=AMBER)
s.box(10.1, 2.3, 0.35, 0.4, MUTED, geom="rightArrow", name="Arrow")
s.box(10.65, 1.7, 2.05, 1.6, PANEL, [para("rules.json", 18, True, RED, space=0), para("Single source, bilingual", 13)], name="Rules", line=RED)
s.card(0.6, 3.7, 4.0, 3.1, "Deterministic, not AI", ["No ML model, no external API", "Score = 1 - product of (1 - weight)", "Thresholds: 0.6 strong, 0.3 some"], AMBER, size=14)
s.card(4.8, 3.7, 3.8, 3.1, "Offline fallback", ["engine.js mirrors engine.py", "Parity test: 168/168 inputs identical", "Service worker caches the app"], TEAL, size=14)
s.card(8.8, 3.7, 3.9, 3.1, "Security", ["textContent only; no innerHTML", "No third-party requests", "Links never fetched (socket-blocked test)"], RED, size=14)

# 8 Testing and evaluation
s = Slide("Testing and evaluation (measured, synthetic data)"); slides.append(s)
b = EV["test2"]
s.box(0.6, 1.6, 4.0, 2.6, PANEL, [
    para("Independent held-out set", 15, True, TEAL, space=0),
    para(f"{b['tp']} of {b['tp'] + b['fn']} scams flagged", 26, True, WHITE, space=6),
    para(f"{b['fp']} of {b['fp'] + b['tn']} genuine flagged", 26, True, WHITE, space=2),
    para(f"Test set B: {b['n']} messages, written after the rules were frozen, run once", 12, False, MUTED, space=6)], name="Headline", anchor="ctr", line=TEAL)
rows = [("Set", "n", "Scams flagged", "Genuine flagged", "Independent?")]
for k, label in (("test2", "Test set B (unseen)"), ("test_v01", "Test set A, first run (v0.1)"), ("test_v02", "Test set A after fixes"), ("dev", "Dev set")):
    d = EV[k]
    rows.append((label, str(d["n"]), f"{pct(d['recall'])} ({d['tp']}/{d['tp'] + d['fn']})", f"{pct(d['false_positive_rate'])} ({d['fp']}/{d['fp'] + d['tn']})",
                 "Yes" if d["independent"] else "No, used for tuning"))
y = 1.6
widths = [2.6, 0.5, 1.55, 1.6, 1.4]
for r_i, row in enumerate(rows):
    x = 4.8
    for c_i, cell in enumerate(row):
        col = TEAL if r_i == 0 else (WHITE if rows[r_i][4] == "Yes" else MUTED)
        s.box(x, y, widths[c_i], 0.5, PANEL if r_i else None, [para(cell, 12 if r_i else 11, r_i == 0 or (c_i == 0 and row[4] == "Yes"), col, space=0)], name="Cell", anchor="ctr", inset=0.08)
        x += widths[c_i] + 0.05
    y += 0.55
s.card(0.6, 4.45, 6.0, 2.4, "Automated tests: 83 passing", [
    "59 pytest: engine, API validation, security headers, rate limit, no logging, evaluation floors",
    "24 Node: JS/Python parity, translations, highlight logic, XSS hygiene"], TEAL, size=13)
s.card(6.8, 4.45, 5.9, 2.4, "How to read these numbers", [
    "All messages are synthetic and written by the developer",
    "Small sets: one error moves a rate by 3-5 points",
    "Not real-world accuracy; not production-grade"], RED, size=13)

# 9 Users and impact
s = Slide("Who it helps and the impact we aim for"); slides.append(s)
s.card(0.6, 1.6, 3.9, 2.5, "UPI-first users", ["New digital-payment users", "Frequent targets of KYC scares and collect requests"], TEAL, size=14)
s.card(4.7, 1.6, 3.9, 2.5, "Families and seniors", ["People forwarding 'is this real?' messages", "Prefer Hindi and plain wording"], AMBER, size=14)
s.card(8.8, 1.6, 3.9, 2.5, "Students and gig workers", ["Fake job, loan and refund offers", "Little room to absorb a loss"], RED, size=14)
s.box(0.6, 4.4, 12.1, 2.4, PANEL, [
    para("Intended impact (goals, not measured outcomes)", 17, True, TEAL, space=0),
    para("Pause a rushed payment with a clear second opinion at the moment of decision.", 15, False, WHITE, bullet=True),
    para("Teach the recurring tactics (urgency, impersonation, PIN-to-receive) so people spot the next one themselves.", 15, False, WHITE, bullet=True),
    para("Route victims to 1930 and cybercrime.gov.in quickly. ScamLens is a decision aid, not a replacement for the bank or the police.", 15, False, WHITE, bullet=True)], name="Impact")

# 10 Status, limits, roadmap
s = Slide("Honest status, limits and roadmap"); slides.append(s)
s.card(0.6, 1.6, 4.0, 5.2, "Built and working", [
    "Paste-and-check with evidence highlighting",
    "24 text signals, 12 link checks, 19 brands",
    "English / Hindi / Hinglish",
    "Offline browser fallback",
    "Practice scenarios",
    "83 automated tests"], TEAL, size=14)
s.card(4.8, 1.6, 4.0, 5.2, "Limits and not verified", [
    "Misses new wording; no sender check",
    "Synthetic-only evaluation, small sets",
    "No automated in-browser click tests (sandbox); phones under 500 px unchecked",
    "Hindi text needs native review",
    "No OCR; no deepfake detection (not claimed)"], RED, size=13)
s.card(9.0, 1.6, 3.7, 5.2, "Roadmap", [
    "Local OCR for screenshots",
    "Larger independent test set from public advisories",
    "More brands and Hinglish patterns",
    "Regional languages",
    "Android share-to-check"], AMBER, size=14)
