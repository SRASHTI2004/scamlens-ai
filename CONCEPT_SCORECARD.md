# Concept scorecard

Scores are 1 to 5 and reflect my judgment from limited research (see RESEARCH.md). They are not measurements.
Feasibility assumed: one developer, offline laptop with 8 GB RAM, zero cost, a few days.

| # | Concept (track) | Originality | Impact | Technical depth | Demo quality | Feasibility | Competition | Zero cost | Total /35 |
|---|---|---|---|---|---|---|---|---|---|
| 1 | **ScamLens**: explainable bilingual scam and UPI-trap checker (3) | 4 | 5 | 4 | 5 | 5 | 3 | 5 | **31** |
| 2 | Deepfake voice-call detector (3) | 4 | 4 | 5 | 3 | 1 | 3 | 2 | 22 |
| 3 | Gig-worker income smoother and fraud-safe wallet (4) | 3 | 4 | 3 | 3 | 3 | 3 | 5 | 24 |
| 4 | Offline heat-alert and community response board (2) | 3 | 4 | 3 | 4 | 4 | 3 | 4 | 25 |
| 5 | Hindi symptom-triage assistant (1) | 2 | 4 | 3 | 4 | 3 | 2 | 3 | 21 |
| 6 | Multilingual skill-gap tutor (5) | 2 | 3 | 3 | 4 | 3 | 1 | 3 | 19 |
| 7 | Crop-advisory voice bot (6) | 3 | 4 | 3 | 3 | 2 | 3 | 3 | 21 |

## Decision: ScamLens

- **Feasible offline at zero cost.** It needs no model downloads, which mattered because the development shell had no internet access.
- **Every warning is explainable.** Explanations are testable and show well in a demo.
- **Deepfake detection was rejected.** It cannot be built credibly at zero cost on this laptop, and the brief forbids unsupported deepfake claims.
- **Health triage was rejected.** Clinical risk is high, and accuracy claims would be hard to support.
- **Main risk: competition** from Google Messages and Truecaller. The mitigation is to differentiate on explanation, Hindi, UPI-specific traps and privacy, not on raw detection.
