@echo off
setlocal enabledelayedexpansion

title Vehicle KB - Startup

echo.
echo ============================================
echo   Vehicle Software Knowledge Base System
echo ============================================
echo.

cd /d "%~dp0"

REM ── 1. Check Ollama ─────────────────────────────
set "OLLAMA_EXE=%LOCALAPPDATA%\Programs\Ollama\ollama.exe"
if not exist "%OLLAMA_EXE%" (
    echo [ERROR] Ollama not found. Please install Ollama first.
    pause
    exit /b 1
)

echo [1/4] Checking Ollama service...
"%OLLAMA_EXE%" list >nul 2>&1
if %errorlevel% neq 0 (
    echo [INFO] Starting Ollama service...
    start "Ollama" /MIN "%OLLAMA_EXE%" serve
    timeout /t 5 /nobreak >nul
)

"%OLLAMA_EXE%" list 2>nul | findstr /i "qwen2.5" >nul
if %errorlevel% neq 0 (
    echo [ERROR] Model qwen2.5:7b not found in Ollama.
    echo   Please import it first via ModelScope.
    pause
    exit /b 1
)
echo [OK] Ollama + qwen2.5:7b ready

REM ── 2. Check Python venv ────────────────────────
echo [2/4] Checking Python environment...
set "PYTHON_EXE=%~dp0backend\venv\Scripts\python.exe"
if not exist "%PYTHON_EXE%" (
    echo [ERROR] Python venv not found at: %PYTHON_EXE%
    pause
    exit /b 1
)

"%PYTHON_EXE%" -c "import fastapi" >nul 2>&1
if %errorlevel% neq 0 (
    echo [INFO] Installing Python dependencies via Tsinghua mirror...
    "%PYTHON_EXE%" -m pip install -r "%~dp0backend\requirements.txt" -i https://pypi.tuna.tsinghua.edu.cn/simple --quiet
    if %errorlevel% neq 0 (
        echo [WARNING] Some dependencies failed to install, trying to continue...
    )
)
echo [OK] Python environment ready

REM ── 3. Start Backend ────────────────────────────
echo [3/4] Starting backend on :8000...
start "Vehicle-KB-Backend" /MIN cmd /c "cd /d %~dp0backend && %PYTHON_EXE% main.py"

echo [INFO] Waiting for backend to be ready...
set RETRY=0
:wait_backend
timeout /t 2 /nobreak >nul
set /a RETRY+=1
powershell -Command "try{$r=Invoke-WebRequest 'http://localhost:8000/api/health' -UseBasicParsing -TimeoutSec 2;exit 0}catch{exit 1}" >nul 2>&1
if %errorlevel% equ 0 goto backend_ok
if %RETRY% lss 15 goto wait_backend
echo [ERROR] Backend failed to start within 30 seconds.
pause
exit /b 1

:backend_ok
echo [OK] Backend running: http://localhost:8000

REM ── 4. Start Frontend ───────────────────────────
echo [4/4] Starting frontend on :5173...

if not exist "%~dp0frontend\node_modules" (
    echo [INFO] Installing frontend dependencies...
    cd /d "%~dp0frontend"
    call npm install
    if %errorlevel% neq 0 (
        echo [ERROR] Frontend dependency install failed.
        pause
        exit /b 1
    )
)

start "Vehicle-KB-Frontend" /MIN cmd /c "cd /d %~dp0frontend && npm run dev"
echo [OK] Frontend started

REM ── Open Browser ────────────────────────────────
timeout /t 3 /nobreak >nul
start http://localhost:5173

echo.
echo ============================================
echo   System Ready!
echo.
echo   Frontend : http://localhost:5173
echo   Backend  : http://localhost:8000
echo   API Docs : http://localhost:8000/docs
echo.
echo   Admin Account: admin / admin123
echo ============================================
echo.
echo Press any key to stop all services...
pause >nul

REM ── Cleanup ─────────────────────────────────────
echo Stopping services...
taskkill /FI "WINDOWTITLE eq Vehicle-KB-Backend*" /F >nul 2>&1
taskkill /FI "WINDOWTITLE eq Vehicle-KB-Frontend*" /F >nul 2>&1
echo Services stopped.
timeout /t 2 /nobreak >nul
exit