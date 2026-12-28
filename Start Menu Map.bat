@echo off
rem Starts the website on this computer and opens it in the browser.
rem uv picks the right Python and packages from pyproject.toml and uv.lock.
cd /d "%~dp0"
uv run --no-dev python app.py
pause
