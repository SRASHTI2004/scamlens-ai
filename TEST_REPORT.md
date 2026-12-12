# Test report

All numbers come from runs on the development machine (Windows 11, Python 3.12.2, Node 20.11.0) on 12 Dec 2026.
Reproduce them with `run_tests.bat`.

## Automated tests: 83 passing, 0 failing (59 pytest + 24 Node)

| Suite | Count | Covers |
|---|---|---|
| `backend/tests/test_engine.py` | 35 | Scam vs genuine messages, urgent-but-genuine, negated OTP advice, Hindi / Hinglish / mixed script, empty / whitespace / non-string / over-long input, control characters, emoji offsets, pathological input speed (< 3 s), no network during link analysis (sockets patched to fail), brand imitation, typosquats, emails and prices not treated as links, sensitive-number notice, no storage or logging calls in the engine, score monotonicity, hard signals not reduced |
| `backend/tests/test_api.py` | 19 | Health, response shape, malformed JSON / fields / types → 422, 5,001 chars → 422, 40 KB body → 413, security headers, rate limit → 429, message text absent from logs and error bodies, path traversal blocked |
| `backend/tests/test_eval.py` | 5 | Recall / FPR floors on the dev set and test set B, no genuine message ever "high", dataset integrity, JS parity fixture current |
| `frontend/tests/engine.test.mjs` | 7 | JS engine input validation, never-safe, UPI trap, negation, code-point offsets, **field-by-field parity with Python on 168 inputs** |
| `frontend/tests/ui.test.mjs` | 17 | EN/HI string keys identical, every engine output key translated, every rule has bilingual text, highlight segmentation (overlaps, out-of-range), meter range, no "safe" wording, sample and simulation data, eval summary consistency, no `innerHTML` / `eval` / inline handlers, no third-party origins |

## Evaluation on labeled synthetic messages

"Flagged" = level medium or high. Positive class = scam.

| Set | n | Rules | Recall | False-positive rate | Precision | Accuracy | Independent |
|---|---|---|---|---|---|---|---|
| **Test set B** (`eval_test2.json`) | 40 | v0.2.1 | **0.90** (18/20) | **0.05** (1/20) | 0.95 | 0.925 | **Yes**: written after freezing, run once |
| Test set A first run (`eval_test.json`) | 60 | v0.1.0 | 0.70 (21/30) | 0.20 (6/30) | 0.78 | 0.75 | Yes at the time |
| Test set A after fixes | 60 | v0.2.1 | 1.00 (30/30) | 0.03 (1/30) | 0.97 | 0.98 | **No** |
| Dev set (`eval_dev.json`) | 56 | v0.2.1 | 1.00 (28/28) | 0.00 (0/28) | 1.00 | 1.00 | **No** |

Only "high" counts as flagged (stricter setting), on test set B: recall 0.55, FPR 0.00.

**How to read this.**
- All messages are synthetic and were written by the same person who wrote the rules. That inflates every number.
- Test set B has 40 messages, so one error moves a rate by 5 points.
- The v0.1 → v0.2 jump on test set A comes from fixing rules using that set's errors. It is not evidence of generalisation.
- These figures say nothing about real-world accuracy.

**Errors on test set B (rules v0.2.1).**
- Missed scam `u09`: a Hinglish electricity cut-off ("connection aaj raat kat jayega"). It is not covered by the English and Hindi utility patterns.
- Missed scam `u15`: an Instagram verification link. Instagram is not in the brand list, so only the risky-TLD signal fired.
- False positive `v16`: a genuine college prize ("You have won the first prize") triggered the prize-lure rule. It was flagged "some warning signs", not "strong".

Results files: `eval/results_*.json`. Summary shown in the app: `frontend/data/eval_summary.json`.

## Manual / visual checks (screenshots in docs/screenshots)

Ten screenshots were captured from the running app with headless Edge (`scripts/shoot.ps1`) and inspected:
- the empty state
- a high-risk UPI trap
- a Hindi UI with a Hindi message
- an urgent-but-genuine notice
- a KYC message with a look-alike link
- a narrow Hinglish result
- practice: the scenario list and feedback on an unsafe choice
- the "How it works" evaluation table
- the narrow empty state

The screenshots confirmed:
- highlights, the verdict, the do-this-now list, link findings and reporting help all render
- the Hindi interface renders
- the low-risk result says "not a guarantee"
- no horizontal overflow at a **500 px** viewport

## Not verified (honest gaps)

- **Interactive browser tests were not run.** In this sandbox, headless Edge does not answer page-level DevTools commands, and `--dump-dom` returned empty output. No automated test covers clicking, keyboard tab navigation, focus movement, the service worker or the in-browser offline fallback. The JS engine and render logic are unit-tested in Node instead.
- **Widths below 500 px were not verified.** Headless Edge lays out at about 500 px minimum, so 360–414 px phone widths are unchecked.
- **No screen-reader testing.** ARIA roles, labels and live regions are in the markup but have not been tested with a screen reader.
- **No real-message testing**, and no native-speaker review of the Hindi.
- **The rate limiter is in-memory and per process.** It resets on restart.

## Process note

During development, headless Edge test runs were stopped with commands that killed all `msedge`, `python` and `node` processes on the machine (`Stop-Process` / `taskkill /IM`). That may have interrupted other running workspaces such as CivicLedger. The screenshot script now stops only the PIDs it starts and picks a free port. It also checks it is talking to ScamLens before taking any screenshot, after one run accidentally captured CivicLedger on a shared port. Those images were deleted.
