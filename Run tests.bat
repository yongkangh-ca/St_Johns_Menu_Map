@echo off
rem Runs every automatic test (see tests\run_tests.py).
cd /d "%~dp0"
uv run python tests\run_tests.py
pause
