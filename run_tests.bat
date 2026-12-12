@echo off
REM Runs every automated test: backend (pytest) and frontend (Node built-in test runner, no npm install needed).
cd /d "%~dp0"
set PYTHONIOENCODING=utf-8
python -m pytest backend/tests -q -p no:cacheprovider || exit /b 1
node frontend/tests/engine.test.mjs || exit /b 1
node frontend/tests/ui.test.mjs || exit /b 1
python eval/run_eval.py data/eval_test2.json || exit /b 1
echo All tests passed.
