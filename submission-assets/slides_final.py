# Editable slide content. Executed in the OOXML builder namespace.
import json

ROOT = pathlib.Path(__file__).resolve().parents[1]
SHOTS = ROOT / "docs" / "screenshots"
summary = json.loads((ROOT / "frontend/data/eval_summary.json").read_text(encoding="utf-8"))
holdout = next(row for row in summary if row["id"] == "test2")
slides = []


def slide(title=None):
    page = Slide(title)
    slides.append(page)
    return page


def lines(page, x, y, w, h, heading, text, accent=TEAL):
    page.box(x, y, w, h, None, [
        para(heading, 21, True, accent, space=0),
        *[para(item, 17, space=13) for item in text],
    ], name=heading, inset=0)


s = slide()
s.box(0, 0, 0.24, 7.5, TEAL, name="Brand accent")
s.box(0.86, 1.35, 11, 0.45, None,
      [para("CYBERSECURITY & DEEPFAKES TRACK", 16, True, TEAL, space=0)], name="Track", inset=0)
s.title_at("ScamLens AI", 0.72, 1.9, 11.7, 1.17, 61)
s.box(0.86, 3.12, 10.8, 1.32, None, [
    para("Spot the warning signs before you pay", 30, True, WHITE, space=0),
    para("A bilingual decision aid for Indian digital-payment users", 20, color=MUTED, space=12),
], name="Subtitle", inset=0)
s.box(0.86, 5.45, 11, 0.8, None,
      [para("Srashti Choudhary  •  NeuralNova  •  Solo participant", 19, color=TEAL, space=0)], name="Participant", inset=0)

s = slide("Scams turn routine messages into urgent decisions")
lines(s, 0.65, 1.8, 5.6, 4.8, "What users see", [
    '“Enter your UPI PIN to receive a refund.”',
    '“Your account will be blocked today. Update KYC.”',
    '“I have a new number. Send money urgently.”',
])
lines(s, 6.8, 1.8, 5.7, 4.8, "Who needs a second opinion", [
    "New UPI users receiving payment requests.",
    "Hindi-speaking family members evaluating forwarded messages.",
    "Students and gig workers targeted by job, loan or refund pitches.",
], AMBER)

s = slide("The message-checking workflow")
lines(s, 0.65, 1.7, 3.8, 4.7, "1. Paste a message", [
    "Use an SMS, chat, email or link after removing personal information.",
    "English, Hindi and common Hinglish wording.",
])
lines(s, 4.75, 1.7, 3.8, 4.7, "2. Review the signs", [
    "Read the risk level and the limits of the check.",
    "Open a highlighted phrase to see why it was flagged.",
], AMBER)
lines(s, 8.85, 1.7, 3.8, 4.7, "3. Verify before acting", [
    "Follow actions matched to the warning signs.",
    "If money was lost, contact the bank and use official reporting channels.",
])

s = slide("Example of a UPI refund trap")
s.pic(SHOTS / "12-release-desktop-upi.png", 0.64, 1.62, 8.32, 4.92,
      "ScamLens desktop result with the UPI warning and recommended actions", top=0.147)
lines(s, 9.25, 1.8, 3.43, 4.9, "Evidence in context", [
    "The message asks for a UPI PIN to receive money.",
    "The result opens with strong warning signs and guidance on independently verifying the payment.",
], AMBER)

s = slide("Hindi and Hinglish support")
s.pic(SHOTS / "13-release-desktop-hindi.png", 0.64, 1.65, 8.25, 4.99,
      "Hindi ScamLens interface explaining a synthetic OTP request")
s.pic(SHOTS / "16-release-mobile-verdict.png", 9.38, 1.65, 2.32, 4.75,
      "ScamLens Hinglish warning at a 390 CSS-pixel mobile viewport")
s.box(8.98, 6.42, 3.42, 0.44, None, [para("Hinglish result at 390 px", 14, color=MUTED, space=0)], name="Mobile caption")

s = slide("Practice before a real message arrives")
s.pic(SHOTS / "14-release-desktop-practice.png", 0.64, 1.67, 7.9, 4.85,
      "Practice mode showing feedback on a simulated UPI refund choice", top=0.015)
lines(s, 8.85, 1.8, 3.87, 4.75, "Three bilingual scenarios", [
    "Refund collect request",
    "KYC phishing link",
    "Relative using a new number",
    "Each choice explains what to do and why.",
])

s = slide("Architecture and technology")
lines(s, 0.65, 1.72, 5.84, 4.7, "Local app", [
    "HTML, CSS and vanilla JavaScript provide the bilingual interface.",
    "FastAPI and Uvicorn serve the app and run the Python engine on loopback.",
    "JavaScript can analyze messages when the local API is unavailable.",
])
lines(s, 6.83, 1.72, 5.84, 4.7, "Browser-only demo", [
    "The static build runs the JavaScript engine directly on the device.",
    "Both engines load the same bilingual rule definitions from rules.json.",
    "A service worker caches app assets. Suspect links are parsed as text.",
], AMBER)
s.box(0.65, 6.35, 12.05, 0.5, None, [
    para("Deterministic rules  •  No model or paid API  •  168 Python / JavaScript parity cases", 15, True, TEAL, space=0),
], name="Technical evidence", inset=0)

s = slide("Synthetic evaluation")
for i, (metric, value, detail) in enumerate([
    ("Accuracy", f'{holdout["accuracy"]:.1%}', "37 of 40 correctly classified"),
    ("Scam recall", f'{holdout["recall"]:.0%}', "18 of 20 scams flagged"),
    ("False-positive rate", f'{holdout["false_positive_rate"]:.0%}', "1 of 20 genuine messages flagged"),
]):
    x = 0.65 + 4.13 * i
    s.box(x, 1.72, 3.95, 2.35, PANEL, [
        para(metric, 16, True, TEAL, space=0), para(value, 45, True, WHITE, space=7),
        para(detail, 15, color=MUTED, space=4),
    ], name=metric, inset=0.20, anchor="ctr")
lines(s, 0.65, 4.45, 12.0, 2.25, "How the benchmark was run", [
    "Test set B contains 40 developer-written messages. Medium and high count as flagged.",
    "Two scams were missed and one genuine prize notice was flagged. Real-world accuracy is unknown.",
])

s = slide("Differentiation and intended social impact")
lines(s, 0.65, 1.8, 5.75, 4.65, "What the tool adds", [
    "Exact phrase highlights with plain-language explanations.",
    "India-specific patterns for UPI collect requests, OTP requests and KYC messages.",
    "Message checks and scam practice in the same bilingual interface.",
])
lines(s, 6.85, 1.8, 5.7, 4.65, "What users can do", [
    "Pause a payment and verify it in their own app.",
    "Learn recurring tactics they may recognize next time.",
    "Find the official channels for reporting a loss or suspicious communication.",
], AMBER)

s = slide("Limitations and next steps")
lines(s, 0.65, 1.8, 5.75, 4.65, "Current limits", [
    "Rules miss new wording and some short messages.",
    "Link checks use the address text. Sender identity and live site behavior remain unknown.",
    "Scope covers pasted text and links. Hindi copy needs native review.",
], AMBER)
lines(s, 6.85, 1.8, 5.7, 4.65, "Next steps", [
    "Measure performance with a larger independently labeled evaluation set.",
    "Extend Hinglish and regional-language coverage.",
    "Explore local screenshot OCR and test workflows with target users.",
])
