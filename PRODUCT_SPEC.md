# Product spec: ScamLens

## Users
- First-time and low-experience UPI users who get KYC scares and collect requests.
- Family members, often older, who forward "is this real?" messages. Many prefer Hindi.
- Students and gig workers targeted by job, loan and refund scams.

## Core journey (built)
1. **Paste.** The user pastes a message or link, or taps a made-up example.
2. **Verdict.** One of three levels, always in words, with an uncertainty band and a confidence note:
   - Strong warning signs
   - Some warning signs
   - No strong warning signs found (not a guarantee)
3. **Do this now.** Numbered steps chosen from the signals found. Examples: a UPI PIN is only for paying; no agency does a "digital arrest"; call your relative on the old number.
4. **Evidence.** The message is redrawn with risky phrases marked. Each category has its own colour and underline style, so colour is not the only cue. Tapping a mark opens its explanation.
5. **Why.** Each signal shows a plain-language reason, the quoted text, and whether it is a strong or supporting sign.
6. **Links.** Each link is listed with its warning signs, and the user is told it was not opened.
7. **Limits.** "What this check cannot tell you", always shown.
8. **Report.** 1930, cybercrime.gov.in, Sanchar Saathi, and the user's bank.

## Other features (built)
- Practice mode: 3 bilingual choice-and-feedback scenarios (refund collect trap, KYC link, "new number" relative) with feedback.
- "How it works" page: no-AI statement, privacy, limitations, and the measured evaluation with independence labels.
- A full English/Hindi interface toggle that remembers the choice. Results re-render in the chosen language without re-analysing.
- Offline fallback with a visible banner and a retry button.

## Safety rules (enforced in code and tests)
- Never output "safe". The lowest level is worded as no strong signs, plus "not a guarantee".
- Never request OTP, PIN, CVV or credentials. Warn if the text contains a 12–19 digit number.
- Never fetch, resolve or open links. A test blocks sockets during analysis.
- No storage or logging of message text. Only the language preference goes in localStorage.
- Strong ("hard") signals cannot be reduced by reassuring wording.

## Out of scope / not built
Screenshot OCR, deepfake or voice analysis, sender verification, regional languages beyond Hindi, a mobile app, and accounts.
