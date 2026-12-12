# ScamLens AI

An explainable, privacy-first scam checker for Indian digital-payment users, in English and Hindi.
Paste a suspicious SMS, WhatsApp or email message, or a link. ScamLens marks the exact phrases that match
known scam patterns, explains each one in plain language and lists safe next steps. It never opens links.

Team **NeuralNova** (Srashti Choudhary, solo, GitHub `SRASHTI2004`). Snow Code 2026, track 3: Cybersecurity & Deepfakes.

<!-- public-release -->
[GitHub Repository](https://github.com/SRASHTI2004/scamlens-ai) · [Live Demo](https://srashti2004.github.io/scamlens-ai/)
<!-- /public-release -->

> **Prototype.** ScamLens is a decision aid built on transparent rules and tested only on synthetic messages.
> It is not production fraud detection and never says a message is safe.

![High-risk result](docs/screenshots/12-release-desktop-upi.png)

## What it does

| Feature | Status |
|---|---|
| Paste-and-check for SMS / WhatsApp / email text, up to 5,000 characters | Working |
| Risk level (strong / some / no strong warning signs), with an uncertainty band and a confidence note | Working |
| Evidence highlighting in the original message, colour + underline style per category, clickable to the explanation | Working |
| 24 text signals: urgency, threats, digital arrest, KYC lures, OTP/PIN requests, UPI collect/QR "receive money" traps, advance fees, prize/job/loan/investment lures, secrecy, remote-access apps, APKs, relative-in-need, wrong-transfer, fake challan, callback lures | Working |
| Static link analysis (never fetched): IP hosts, shorteners, look-alike / typosquatted brand domains, brand-in-subdomain, punycode, risky TLDs, `@` tricks, message-names-brand-but-link-goes-elsewhere | Working |
| Reassurance handling: routine debit alerts, OTP notices and safety advice lower weak signals only; strong signals are never reduced | Working |
| English, Hindi (Devanagari) and Hinglish input; full English/Hindi interface | Working (Hindi copy needs native-speaker review) |
| Safe next steps + Indian reporting channels (1930, cybercrime.gov.in, Sanchar Saathi) | Working |
| Offline fallback: equivalent browser rules if the server is unreachable | Verified in Edge. The static demo also reloads offline after its first successful visit. |
| Scam-awareness practice: 3 bilingual choice-and-feedback scenarios | Working |
| Screenshot upload / OCR | **Not built** (no free local OCR engine was available offline) |
| Deepfake detection | **Not built, and not claimed** |

**Is it AI?** No. The analysis is deterministic rules in `shared/rules.json`. There is no machine-learning model and no external AI service.

## Run it (Windows)

Requires Python 3.12 and, for frontend tests, Node.js 20 or newer. No npm install. Installing Python dependencies requires package access. Both run modes need no API key. Run these commands from the project root or the extracted ZIP root.

```bat
python -m pip install -r requirements.txt
start.bat
```

Open http://127.0.0.1:8000. If port 8000 is taken, run `start.bat 8010` and open http://127.0.0.1:8010.

Equivalent single command:

```bat
python -m uvicorn scamlens.api:app --app-dir backend --host 127.0.0.1 --port 8000 --no-access-log
```

Demo deep links: `/?sample=refund&auto=1`, `/?sample=hindi_otp&auto=1&lang=hi`, `/?tab=practice`, `/?tab=about`.

## Test it

```bat
run_tests.bat
```

This runs 63 backend tests, 24 frontend tests and evaluation set B. Run `python scripts/smoke_release.py` for live loopback HTTP checks and a static build preview. See [TEST_REPORT.md](TEST_REPORT.md).

## Measured results (synthetic data only)

| Set | Messages (scam / genuine) | Rules | Scams flagged | Genuine flagged | Independent? |
|---|---|---|---|---|---|
| Test set B (`eval_test2.json`) | 40 (20 / 20) | v0.2.1 | **90%** (18/20) | **5%** (1/20) | Reported holdout. Same developer authored messages and rules. |
| Test set A, first run | 60 (30 / 30) | v0.1.0 | 70% (21/30) | 20% (6/30) | Yes, at the time |
| Test set A, after fixes | 60 (30 / 30) | v0.2.1 | 100% (30/30) | 3% (1/30) | No: rules were fixed using its errors |
| Dev set | 56 (28 / 28) | v0.2.1 | 100% (28/28) | 0% (0/28) | No: used to write the rules |

"Flagged" means level "some" or "strong" warning signs. On set B, accuracy was **92.5%** (37/40). All messages were written by the developer. The sets are small,
so the true error rates on real traffic are unknown and could be much worse.

## Project layout

```
shared/rules.json         all rules, weights, bilingual explanations (single source of truth)
backend/scamlens/         engine.py (analysis), urls.py (static link checks), api.py (FastAPI + security)
backend/tests/            pytest: engine, API/security, evaluation floors, JS-parity fixture freshness
frontend/                 index.html, css/, js/ (app, engine port, i18n, render), data/, sw.js
frontend/tests/           Node tests: engine parity with Python, UI logic, i18n, XSS hygiene
data/                     labeled synthetic datasets (dev, test A, test B) + parity edge cases
eval/                     run_eval.py, results JSON, rule-revision scripts (audit trail)
scripts/                  dump_py.py (parity fixture), build_eval_summary.py, shoot.ps1 (screenshots)
submission-assets/        PPTX + generator
docs/                     screenshots, architecture diagram, demo script, project description
```

## Documentation

[RESEARCH](RESEARCH.md) · [CONCEPT_SCORECARD](CONCEPT_SCORECARD.md) · [PRODUCT_SPEC](PRODUCT_SPEC.md) · [ARCHITECTURE](ARCHITECTURE.md) ·
[TEST_REPORT](TEST_REPORT.md) · [PROGRESS](PROGRESS.md) · [HANDOVER](HANDOVER.md) · [SUBMISSION_CHECKLIST](SUBMISSION_CHECKLIST.md) ·
[Demo script](docs/DEMO_SCRIPT.md) · [Project description](docs/PROJECT_DESCRIPTION.md)

## Static demo and release assets

Use the [deployment guide](docs/DEPLOYMENT.md) to preview the browser-only build or publish it to GitHub Pages. The editable deck is in `submission-assets/`. Run `python scripts/package_source.py` to build the source ZIP in the same directory. [Event requirements](HACKATHON.md) records what the public listing confirms.

## Limitations

- Rules miss new scam wording. Short messages with no link are the weakest case.
- It cannot see who sent a message. Sender IDs can be spoofed.
- Links are judged from their text only, so a clean-looking domain can still be malicious.
- Hinglish coverage is thinner than English or Hindi. Other Indian languages are not supported.
- Evaluation uses small synthetic sets written by the same person who wrote the rules.
- Hindi interface text was drafted with AI assistance and has not been reviewed by a native speaker.
