# Quick Start Script for Backend
# This script activates the virtual environment and starts the server

Write-Host "🚀 Starting ProcureAI Backend..." -ForegroundColor Cyan

# Activate virtual environment
if (Test-Path "venv\Scripts\Activate.ps1") {
    Write-Host "📦 Activating virtual environment..." -ForegroundColor Yellow
    & .\venv\Scripts\Activate.ps1
    
    Write-Host "🚀 Starting FastAPI server..." -ForegroundColor Green
    Write-Host "   Backend: http://localhost:8000" -ForegroundColor Cyan
    Write-Host "   API Docs: http://localhost:8000/api/docs" -ForegroundColor Cyan
    Write-Host "`n   Press Ctrl+C to stop the server`n" -ForegroundColor Yellow
    
    python -m app.main
} else {
    Write-Host "❌ Virtual environment not found!" -ForegroundColor Red
    Write-Host "   Please run setup first:" -ForegroundColor Yellow
    Write-Host "   python -m venv venv" -ForegroundColor Cyan
    Write-Host "   .\venv\Scripts\activate" -ForegroundColor Cyan
    Write-Host "   pip install -r requirements.txt" -ForegroundColor Cyan
}
