@echo off
cd /d "%~dp0"
where py >nul 2>&1
if errorlevel 1 (
    python adi.py
) else (
    py -3 adi.py
)
if errorlevel 1 pause
