@echo off
REM Starts ScamLens on http://127.0.0.1:8000 . Change the port below if 8000 is busy.
cd /d "%~dp0"
set PORT=8000
if not "%1"=="" set PORT=%1
echo ScamLens: open http://127.0.0.1:%PORT% in your browser. Press Ctrl+C to stop.
python -m uvicorn scamlens.api:app --app-dir backend --host 127.0.0.1 --port %PORT% --no-access-log
