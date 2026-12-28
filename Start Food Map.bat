@echo off
rem Shows the website on this computer and opens it in the browser.
cd /d "%~dp0"
uv run --no-dev python tools\start_site.py
pause
