@echo off
setlocal
title ADI AI - Optional local conversation setup
echo Chat uses Ollama and downloads the Qwen 2.5 1.5B model to this laptop.
choice /m "Install Ollama if needed and download the model"
if errorlevel 2 exit /b
set "PATH=%LOCALAPPDATA%\Programs\Ollama;%PATH%"
where ollama >nul 2>&1
if errorlevel 1 (
    winget install --id Ollama.Ollama --exact --source winget || goto fail
)
ollama pull qwen2.5:1.5b || goto fail
echo Ready. Start Voice.cmd and say "Ask what is machine learning".
pause
exit /b
:fail
echo Start Ollama, then retry. If missing, install it from https://ollama.com/download/windows
pause
