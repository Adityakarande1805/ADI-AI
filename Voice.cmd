@echo off
setlocal
cd /d "%~dp0"
title ADI AI - Hands-free Windows assistant
if exist ".voice\Scripts\python.exe" goto deps
echo First run installs voice packages into .voice and downloads an English speech model.
echo ADI listens through your default microphone while this session is running.
choice /m "Set up hands-free voice"
if errorlevel 2 exit /b
py -3.12 -m venv .voice 2>nul || py -3.11 -m venv .voice 2>nul || python -m venv .voice
if not exist ".voice\Scripts\python.exe" (
 echo Install 64-bit Python 3.12 with the Python launcher from python.org and retry.
 goto fail
)
:deps
if exist ".voice\installed-v1" goto run
".voice\Scripts\python.exe" -m pip install -r requirements-voice.txt || goto fail
echo ready>".voice\installed-v1"
:run
".voice\Scripts\python.exe" -u handsfree.py
if errorlevel 1 goto fail
exit /b
:fail
echo Setup or voice failed. See the message above and README.md.
pause
