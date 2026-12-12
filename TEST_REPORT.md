# ScamLens AI release verification

Windows, Python 3.12.2, Node 20.11.0 and headless Microsoft Edge. Testing used synthetic messages and local servers. No malicious URL was opened.

## Commands and results

| Command or check | Result |
|---|---|
| `cmd /d /c run_tests.bat` | PASS. 63 pytest and 24 Node tests. Test set B evaluation completed. One Starlette/AnyIO deprecation warning. |
| `python scripts/smoke_release.py` | PASS. Actual Uvicorn and static preview processes started on loopback. Six examples, blank/type validation, 5,000/5,001-character boundaries, 32 KB body cap and 11 static assets at `/scamlens/`. |
| `python -m ruff check backend scripts/build_static.py scripts/smoke_release.py scripts/package_source.py` | PASS. |
| `node --check` for each frontend JavaScript file | PASS. The frontend build consists of static assets and native JavaScript modules. |
| `python scripts/build_static.py` | PASS. Built the browser-only demo using the shared rules. |
| `python scripts/package_source.py` and the test, build and smoke commands from its fresh extraction | PASS. Inspected the exact ZIP allowlist and CRCs before extraction. Verified every member against the release tree, then ran tests, loopback smoke and the browser workflow from the verified extracted root. |
| Clean virtual environment dependency installation against public PyPI | BLOCKED. The sandbox returned no available distribution for the first pinned package, FastAPI. The existing system Python installation satisfied `requirements.txt` and was used for extracted-source testing. |
| Editable PPTX package and geometry checks | PASS for the package, 10 slides and geometry. Reviewed approximated slide previews and the embedded source images. Native PowerPoint export was blocked by Windows COM error `0x80070520`. |

The four added backend cases verify streamed-body rejection and that malformed or overlong request bodies do not appear in errors. Existing tests also cover rate limits, response headers, Unicode spans, XSS-safe rendering helpers, bilingual UI keys, practice data and Python/JavaScript parity on 168 cases.

## Browser workflow

- **PASS** at desktop 1366 px. Empty form, blank and overlong validation, 5,000-character boundary, Clear, English UPI refund trap, Hindi OTP request and interface toggle, Hinglish relative impersonation, look-alike KYC URL, and two benign samples. Confirmed strong warnings for the four scam examples and the lowest tier for both benign examples. The tests also cover medium risk and explainability.
- **PASS** for opened evidence, keyboard focus into the explanation, arrow-key tab navigation, practice choice feedback and completion, delayed loading, cancellation on Clear, simulated API failure with browser fallback, retry and the error when the rules and API are both unavailable. The worked flow emitted no page exceptions or error-level browser logs.
- **PASS** for mobile emulation at 360, 390 and 414 px. Checked page-level overflow in Check, Practice and How it works. The evaluation table can scroll in its own container.
- **PASS** for the static app under the project subpath. Checked browser-only analysis without an API request and offline reload after the app shell was cached.
- Reviewed the form and data flow for credential handling. The UI requests a redacted message or link, warns users to remove secrets and personal details, and has no banking credential fields. The link test checks for zero external requests. The lowest risk text advises independent verification and gives no safety guarantee.
- **NOT RUN** on physical phones and with a screen reader. The Clipboard API success path depends on the browser permission context and was not asserted. Hindi copy lacks native-speaker review. No real customer messages or users were used.

Release captures in `docs/screenshots/` are numbered 11-16. Captures 01-10 are from the original implementation, including the original 500 px narrow layout. The deck embeds release-era captures.

## Evaluation methodology and result

The positive class is scam. Medium and high count as flagged. Metrics use the original labels and frozen rule versions. Rerunning current rules reproduced all checked-in output JSONs for development, set A after tuning, and set B. Extracting Git snapshot 8ce65b9 and rerunning its evaluator also reproduced the historical v0.1 set A output exactly. Normalized exact-text checks found no duplicates within or across the three sets. This does not establish independence from wording patterns used to design the rules. The same developer authored all synthetic messages and the rules. Set B was committed with v0.2.1. The author's description of writing it after the freeze cannot be independently established from Git. The takeover made no detection-rule changes.

| Set | Accuracy | Scam recall | False-positive rate |
|---|---:|---:|---:|
| Set B, 40 synthetic messages, v0.2.1 | 92.5% (37/40) | 90% (18/20) | 5% (1/20) |
| Set A after tuning, v0.2.1 | 98.3% (59/60) | 100% (30/30) | 3.3% (1/30) |
| Set A first run, historical v0.1 | 75% (45/60) | 70% (21/30) | 20% (6/30) |
| Development set, used for tuning | 100% (56/56) | 100% (28/28) | 0% (0/28) |

Set B precision was 94.7% (18/19). At the high-only threshold, recall was 55% (11/20), FPR 0% (0/20), and accuracy 77.5% (31/40). Set B has 33 English, 4 Hindi and 3 mixed-language examples. These subsets are too small to estimate language-specific reliability. The two misses were a Hinglish utility cut-off and an Instagram verification lure. A genuine college prize was flagged. Real-world accuracy is unknown.

[Official reporting guidance from the Department of Telecommunications](https://www.pib.gov.in/PressReleasePage.aspx?PRID=2307871&lang=1&reg=48)

## Final publication handoff

| Check | Result |
|---|---|
| `cmd /c run_tests.bat` and `python scripts/smoke_release.py` | PASS on the release workspace. Local English, Hindi and Hinglish scam samples returned high risk. The browser-only preview served all 11 expected assets at a project subpath and exposed no Python API. |
| `python -m ruff check backend eval scripts` and `node --check` on the front-end scripts and service worker | PASS. |
| Public GitHub and Pages checks | BLOCKED. This shell denied outbound GitHub sockets with WinError 10013. Public browser flows, asset loads, console output and offline reload have yet to be verified on Pages. The browser evidence above is from the earlier local run. |
| PPTX package and preflight | PASS for the existing 10-slide package and approximate local rendering. A test copy confirmed hyperlink relationships and nonoverlapping title-slide placement with only two package parts changed. The submission PPTX awaits verified URLs. |
| Repository privacy review | No credential patterns found in the reviewed release paths or reachable history. Test fixtures contain illustrative email and URL examples. New public commits use GitHub's no-reply author email when made through the deployment guide. |
