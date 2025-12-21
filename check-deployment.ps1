# Pre-Deployment Checklist Script
# Run this before deploying to verify everything is ready

Write-Host "🚀 ProcureAI Deployment Readiness Check" -ForegroundColor Cyan
Write-Host "=========================================`n" -ForegroundColor Cyan

$allGood = $true

# Check 1: Git initialized
Write-Host "Checking Git..." -NoNewline
if (Test-Path .git) {
    Write-Host " ✓ Git initialized" -ForegroundColor Green
} else {
    Write-Host " ✗ Git not initialized" -ForegroundColor Red
    Write-Host "  Run: git init" -ForegroundColor Yellow
    $allGood = $false
}

# Check 2: GitHub remote
Write-Host "Checking GitHub remote..." -NoNewline
$remote = git remote -v 2>$null
if ($remote) {
    Write-Host " ✓ GitHub remote configured" -ForegroundColor Green
} else {
    Write-Host " ✗ No GitHub remote" -ForegroundColor Red
    Write-Host "  Run: git remote add origin <your-repo-url>" -ForegroundColor Yellow
    $allGood = $false
}

# Check 3: Backend requirements.txt
Write-Host "Checking requirements.txt..." -NoNewline
if (Test-Path backend/requirements.txt) {
    Write-Host " ✓ Found" -ForegroundColor Green
} else {
    Write-Host " ✗ Missing" -ForegroundColor Red
    $allGood = $false
}

# Check 4: Frontend package.json
Write-Host "Checking package.json..." -NoNewline
if (Test-Path frontend/package.json) {
    Write-Host " ✓ Found" -ForegroundColor Green
} else {
    Write-Host " ✗ Missing" -ForegroundColor Red
    $allGood = $false
}

# Check 5: .env.example
Write-Host "Checking .env.example..." -NoNewline
if (Test-Path backend/.env.example) {
    Write-Host " ✓ Found" -ForegroundColor Green
} else {
    Write-Host " ⚠ Missing (optional)" -ForegroundColor Yellow
}

# Check 6: Dockerfile
Write-Host "Checking Dockerfile..." -NoNewline
if (Test-Path backend/Dockerfile) {
    Write-Host " ✓ Found" -ForegroundColor Green
} else {
    Write-Host " ⚠ Missing (optional)" -ForegroundColor Yellow
}

# Check 7: Gemini API Key reminder
Write-Host "`nIMPORTANT REMINDERS:" -ForegroundColor Yellow
Write-Host "===================" -ForegroundColor Yellow
Write-Host "1. Get Gemini API Key: https://makersuite.google.com/app/apikey" -ForegroundColor White
Write-Host "2. Choose platform: Railway or Render" -ForegroundColor White
Write-Host "3. Have GitHub account ready" -ForegroundColor White

# Summary
Write-Host "`n=========================================`n" -ForegroundColor Cyan
if ($allGood) {
    Write-Host "✓ ALL CHECKS PASSED - Ready to deploy!" -ForegroundColor Green
    Write-Host "`nNext steps:" -ForegroundColor Cyan
    Write-Host "1. Read DEPLOY_NOW.md" -ForegroundColor White
    Write-Host "2. Choose Railway or Render" -ForegroundColor White
    Write-Host "3. Follow the guide" -ForegroundColor White
} else {
    Write-Host "✗ Some checks failed - Fix issues above" -ForegroundColor Red
}

Write-Host "`nDeployment guides:" -ForegroundColor Cyan
Write-Host "- Quick start: DEPLOY_NOW.md" -ForegroundColor White
Write-Host "- Railway: DEPLOY_RAILWAY.md" -ForegroundColor White
Write-Host "- Render: DEPLOY_RENDER.md" -ForegroundColor White
Write-Host "- Full guide: DEPLOYMENT_GUIDE.md" -ForegroundColor White
