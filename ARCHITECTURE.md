# Architecture

![Architecture](docs/architecture.svg)

```
Browser (frontend/)                                   Local server (backend/)
+----------------------------------+   POST /api/analyze   +------------------------------+
| index.html + app.js (UI, i18n)   | --------------------> | api.py (FastAPI)             |
|   render.js (highlights, meter)  |   JSON result         |  - 32 KB body cap, 5000 chars|
|   engine.js  (offline fallback)  | <-------------------- |  - 60 req/min per IP         |
|   sw.js (caches the app shell)   |                       |  - CSP, nosniff, no-store    |
+---------------+------------------+                       |  - no docs, no logging       |
                |  GET /shared/rules.json                  |        |                     |
                +----------------------------------------> | engine.py + urls.py          |
                                                           +--------+---------------------+
                              shared/rules.json  <-----------------+
                (signals, weights, bilingual text, URL brand list) single source of truth
```

## Analysis pipeline (same in `engine.py` and `engine.js`)
1. **Validate.** The input must be a string, 5,000 characters or fewer, and not blank. Control characters are replaced.
2. **Links first.** URLs are extracted from text (scheme, `www.`, or a bare domain with a known TLD) and parsed without any network call. The checks flag:
   - IP hosts, `@` in the authority, and punycode or non-ASCII hosts
   - shorteners and risky TLDs
   - hyphen-heavy and deep sub-domains
   - action keywords in the host (verify, kyc, refund...)
   - brand imitation: tokens equal to a brand, leetspeak-normalised, or 1 edit away (Levenshtein), on a host that is not an official domain
   - "message names a brand, link goes elsewhere"
3. **Mitigators.** Routine transaction alerts, OTP-delivery notices, safety advice and "all links are official for the named brand". Their combined reduction is capped at 60% and applies only to non-hard signals.
4. **Text signals.** 24 signals, each with regex patterns, a weight and a hard/soft flag. Credential requests are skipped when preceded by a negation ("never share", "न बताएं").
5. **Score.** A noisy-OR of the signal weights: `1 − Π(1 − wᵢ)`. Levels: high ≥ 0.60, medium ≥ 0.30, otherwise low. This is a heuristic, not a probability. The UI says so.
6. **Explain.** The output includes highlight spans in Unicode code points, merged spans, the signals with bilingual reasons, URL findings, uncertainty notes, actions, and a sensitive-number notice.

## Why two engines
The browser engine keeps the tool working if the local server is down. The Node test
`frontend/tests/engine.test.mjs` compares the JS engine with the Python engine on 168 inputs, covering all datasets and edge cases such as emoji, Devanagari, URLs and newlines. Every field must match, including highlight offsets.

## Security controls
- Input validation is done in Pydantic and again in the engine.
- The stream is capped at 32 KB before JSON parsing. Validation errors contain a fixed code. The per-IP rate limiter is in memory and applies to the local API.
- CSP is `default-src 'self'` with no inline scripts or styles. Clickjacking (`frame-ancestors 'none'`, `X-Frame-Options`) and MIME sniffing (`nosniff`) are blocked.
- The UI writes text only through `textContent` or text nodes. A test forbids `innerHTML`, `eval` and inline handlers.
- No third-party requests, fonts, analytics or CDNs. A test checks the sources.
- No persistence of message text on the server or in the browser.

## Public demo build

The published configuration is a static demo. It loads the existing browser engine and never sends analysis requests. URL resolution and the service worker use the deployment subpath. The local FastAPI app remains available on loopback. See [deployment instructions](docs/DEPLOYMENT.md).
