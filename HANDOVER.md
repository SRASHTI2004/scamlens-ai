# Handover

## Run the prototype

```powershell
python -m pip install -r requirements.txt
.\start.bat
```

Open http://127.0.0.1:8000. Use `.\start.bat 8010` if the port is busy. `.\run_tests.bat` runs both suites and the set B evaluation. `python scripts/smoke_release.py` starts and stops its own loopback servers to check the local API and static build.

## Update the rules deliberately

After editing `shared/rules.json`, regenerate the parity fixture with `python scripts/dump_py.py` and run both test suites. Keep historical benchmarks tied to their rule versions. The current benchmark has already been inspected. Reserve a new holdout before tuning rules against known misses.

## Rebuild deliverables

- Run `python submission-assets/build_pptx.py` to regenerate the editable deck from the recorded screenshots and evaluation summary.
- Run `python scripts/build_static.py` to generate the browser-only public demo.
- Run `python scripts/package_source.py` to assemble the ZIP, inspect the member list, and extract it into a fresh workspace-local verification directory. Rerun tests and the smoke command from the new directory before sharing the ZIP.
- Use the [submission checklist](SUBMISSION_CHECKLIST.md) for the final organizer and Drive gates.
