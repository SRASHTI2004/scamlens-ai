# Handover

## Start
```bat
cd C:\Users\Srashti\Documents\DecemberHackathons\SnowCode2026
python -m pip install -r requirements.txt   :: already satisfied on this laptop
start.bat                                   :: http://127.0.0.1:8000 ; or: start.bat 8010
run_tests.bat                               :: all tests
```

## Change a rule
1. Edit `shared/rules.json`. Both engines read it.
2. Run `python scripts/dump_py.py` to regenerate the JS parity fixture.
3. Run `python scripts/build_eval_summary.py` to refresh the results shown in the app.
4. Run `run_tests.bat`.
5. Do **not** tune on `data/eval_test2.json`. It is the last independent set. Write a new held-out set for the next honest number.

## Regenerate assets
- Screenshots: `powershell -NoProfile -File scripts\shoot.ps1`. It uses a free port, verifies it is ScamLens, and stops only its own processes.
- Deck: `python submission-assets\build_pptx.py`, then open it in PowerPoint to check layout.

## Known issues / next steps
- Gaps on test set B: Hinglish utility cut-off, unknown brands (Instagram), and genuine "you have won" messages.
- Interactive browser tests, phone widths below 500 px, and screen-reader checks are not done.
- Hindi copy needs native-speaker review.
- Possible next features: local OCR for screenshots (e.g. Tesseract, if it can be installed), more brands, regional languages, and a bigger independent evaluation set from public advisories.

## Manual steps for you
1. Open the PPTX in PowerPoint and check that no text overflows.
2. Upload the PPTX to Google Drive and set sharing to "Anyone with the link can view".
3. Fill in the organisers' Google Form. Nothing has been published or submitted.
4. Optionally, push the repo to GitHub `SRASHTI2004` and record the demo using `docs/DEMO_SCRIPT.md`.
