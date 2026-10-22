@echo off
REM OLLAMA Startup Script for Windows (Batch version)
REM This script starts OLLAMA server and ensures the llama2 model is available

echo.
echo ========================================
echo OLLAMA Startup Script
echo ========================================
echo.

REM Check if OLLAMA is installed
ollama --version >nul 2>&1
if errorlevel 1 (
    echo [X] OLLAMA is not installed or not in PATH
    echo Download from: https://ollama.ai
    pause
    exit /b 1
)

echo [OK] OLLAMA found
echo.

echo Checking installed models...
ollama list | findstr /i "llama2" >nul 2>&1
if errorlevel 1 (
    echo.
    echo Pulling llama2 model (this may take a few minutes)...
    echo.
    call ollama pull llama2
    if errorlevel 1 (
        echo [X] Failed to pull llama2 model
        pause
        exit /b 1
    )
    echo [OK] llama2 model downloaded successfully
) else (
    echo [OK] llama2 model is already installed
)

echo.
echo ========================================
echo Starting OLLAMA server...
echo ========================================
echo.
echo Server will run at: http://localhost:11434
echo Press Ctrl+C to stop the server
echo.

call ollama serve
pause
