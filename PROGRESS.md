# Progress log

| Step | Result |
|---|---|
| Environment check | Python 3.12.2, Node 20.11.0, Git available. **The shell has no internet** (pip/npm fail with DNS errors). FastAPI, uvicorn, pytest and httpx were already installed globally. python-pptx and React are not installable. |
| Concept | ScamLens chosen. Research was cut short by the Round 1 deadline (see RESEARCH.md, CONCEPT_SCORECARD.md). |
| Round 1 deck | `submission-assets/SnowCode2026_NeuralNova.pptx` (10 slides, concept stage) was generated with a standard-library OOXML writer. |
| Rules engine v0.1 | 20 signals + link checks. Dev set: 27/28 scams flagged, 0 false positives. |
| Held-out test A, v0.1 | **70% recall, 20% FPR** (first and only independent run on that set). |
| Rules v0.2 / v0.2.1 | Fixed the errors seen on test A: secrecy-rule bug, relative-message weight, Hindi utility reach, new signals. Fixed a Hindi negation bug. Test A then reached 100% / 3%, but it is **no longer independent**. |
| Test set B | Written after the freeze and run once: **90% recall, 5% FPR**. |
| JS offline engine | Ported. The parity test found one real bug: emoji length counted in UTF-16 units instead of code points. Fixed. 168/168 inputs now match the Python output. |
| API | Validation, body cap, rate limit, security headers, no docs endpoint, no logging. |
| UI | Check / Practice / How it works pages, EN/HI, offline banner, empty / loading / error states. Mobile overflow fixed. Narrow signal headers fixed. |
| Tests | 59 pytest + 24 Node, all passing. |
| Screenshots | 10 genuine screenshots taken with headless Edge. One batch accidentally captured CivicLedger on a shared port and was deleted. The script now verifies the server identity. |
| Browser automation | DevTools-driven interaction tests could not run in the sandbox. Dropped by decision; documented in TEST_REPORT.md. |
| Final deck | Rebuilt with real screenshots and measured results. |
| Package | Source ZIP in `submission-assets/`. |
