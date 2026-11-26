@echo off
setlocal enabledelayedexpansion

REM Set working root
cd /d "c:\Users\vanas\OneDrive\Desktop\Cloud"

REM Check if Backend port 8000 is listening
netstat -ano | findstr /R "8000.*LISTENING" >nul 2>&1
if errorlevel 1 (
    echo [1/2] Launching Backend Server...
    start "FloodGuard Backend" /min cmd /c "cd /d c:\Users\vanas\OneDrive\Desktop\Cloud\backend && python -m uvicorn app.main:app --host 127.0.0.1 --port 8000"
    timeout /t 3 /nobreak >nul
) else (
    echo [1/2] Backend Server is active.
)

REM Check if Frontend port 3000 is listening
netstat -ano | findstr /R "3000.*LISTENING" >nul 2>&1
if errorlevel 1 (
    echo [2/2] Launching Frontend Web Server...
    start "FloodGuard Frontend" /min cmd /c "cd /d c:\Users\vanas\OneDrive\Desktop\Cloud\frontend && npm.cmd run dev"
    timeout /t 3 /nobreak >nul
) else (
    echo [2/2] Frontend Web Server is active.
)

REM Open in default web browser
echo Launching application in browser...
start "" "http://localhost:3000"

exit
