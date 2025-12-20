# ProcureAI Backend Setup Script
# Run this after: pip install -r requirements.txt completes

Write-Host "🚀 ProcureAI Backend Setup" -ForegroundColor Cyan
Write-Host "================================`n" -ForegroundColor Cyan

# Step 1: Create .env file
Write-Host "📝 Step 1: Creating .env file..." -ForegroundColor Yellow

if (Test-Path ".env") {
    Write-Host "   ⚠️  .env file already exists. Skipping..." -ForegroundColor Yellow
} else {
    Copy-Item ".env.example" ".env"
    Write-Host "   ✅ .env file created from .env.example" -ForegroundColor Green
    Write-Host "   ⚠️  IMPORTANT: Edit .env and add your GEMINI_API_KEY" -ForegroundColor Red
    Write-Host "   Get your key from: https://makersuite.google.com/app/apikey`n" -ForegroundColor Cyan
}

# Step 2: Check PostgreSQL
Write-Host "📊 Step 2: Checking PostgreSQL..." -ForegroundColor Yellow

# Try to check if PostgreSQL is accessible
try {
    $pgTest = & psql --version 2>&1
    if ($pgTest -match "psql") {
        Write-Host "   ✅ PostgreSQL client found: $pgTest" -ForegroundColor Green
    }
} catch {
    Write-Host "   ⚠️  PostgreSQL client (psql) not found in PATH" -ForegroundColor Yellow
    Write-Host "   Make sure PostgreSQL is installed and running`n" -ForegroundColor Yellow
}

# Step 3: Database setup instructions
Write-Host "`n📁 Step 3: Database Setup" -ForegroundColor Yellow
Write-Host "   Run these commands to create the database:" -ForegroundColor White
Write-Host "   " -NoNewline
Write-Host "createdb procureai" -ForegroundColor Cyan
Write-Host "   OR if you have password authentication:" -ForegroundColor White
Write-Host "   " -NoNewline
Write-Host "psql -U postgres -c `"CREATE DATABASE procureai;`"" -ForegroundColor Cyan

# Step 4: Seed database
Write-Host "`n🌱 Step 4: After database is created, seed the registry data:" -ForegroundColor Yellow
Write-Host "   " -NoNewline
Write-Host "python seed_db.py" -ForegroundColor Cyan

# Step 5: Run server
Write-Host "`n🚀 Step 5: Start the backend server:" -ForegroundColor Yellow
Write-Host "   " -NoNewline
Write-Host "python -m app.main" -ForegroundColor Cyan

Write-Host "`n================================" -ForegroundColor Cyan
Write-Host "📋 Quick Checklist:" -ForegroundColor Green
Write-Host "   [ ] Edit .env and add GEMINI_API_KEY" -ForegroundColor White
Write-Host "   [ ] Create PostgreSQL database: createdb procureai" -ForegroundColor White
Write-Host "   [ ] Seed the database: python seed_db.py" -ForegroundColor White
Write-Host "   [ ] Start server: python -m app.main" -ForegroundColor White
Write-Host "`n🌐 Backend will run on: http://localhost:8000" -ForegroundColor Cyan
Write-Host "📚 API Docs: http://localhost:8000/api/docs`n" -ForegroundColor Cyan
