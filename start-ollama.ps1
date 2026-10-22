# OLLAMA Startup Script for Windows
# This script starts OLLAMA server and ensures the llama2 model is available

Write-Host "========================================" -ForegroundColor Cyan
Write-Host "OLLAMA Startup Script" -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""

# Check if OLLAMA is installed
try {
    $ollamaVersion = ollama --version 2>$null
    if ($LASTEXITCODE -ne 0) {
        Write-Host "❌ OLLAMA is not installed or not in PATH" -ForegroundColor Red
        Write-Host "Download from: https://ollama.ai" -ForegroundColor Yellow
        exit 1
    }
    Write-Host "✓ OLLAMA found: $ollamaVersion" -ForegroundColor Green
} catch {
    Write-Host "❌ OLLAMA is not installed or not in PATH" -ForegroundColor Red
    exit 1
}

Write-Host ""
Write-Host "Checking installed models..." -ForegroundColor Cyan
$models = ollama list

if ($models -match "llama2") {
    Write-Host "✓ llama2 model is already installed" -ForegroundColor Green
} else {
    Write-Host "⬇️  Pulling llama2 model (this may take a few minutes)..." -ForegroundColor Yellow
    ollama pull llama2
    if ($LASTEXITCODE -eq 0) {
        Write-Host "✓ llama2 model downloaded successfully" -ForegroundColor Green
    } else {
        Write-Host "❌ Failed to pull llama2 model" -ForegroundColor Red
        exit 1
    }
}

Write-Host ""
Write-Host "========================================" -ForegroundColor Cyan
Write-Host "Starting OLLAMA server..." -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""
Write-Host "Server will run at: http://localhost:11434" -ForegroundColor Yellow
Write-Host "Press Ctrl+C to stop the server" -ForegroundColor Yellow
Write-Host ""

# Start OLLAMA server
ollama serve
