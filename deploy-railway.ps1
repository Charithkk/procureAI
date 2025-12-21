# Quick Deploy to Railway
# This script automates Railway deployment

Write-Host "🚀 Quick Deploy to Railway" -ForegroundColor Cyan
Write-Host "===========================`n" -ForegroundColor Cyan

# Check if Railway CLI is installed
Write-Host "Checking Railway CLI..." -NoNewline
$railwayCli = Get-Command railway -ErrorAction SilentlyContinue
if (-not $railwayCli) {
    Write-Host " Not found!" -ForegroundColor Red
    Write-Host "`nInstalling Railway CLI...`n" -ForegroundColor Yellow
    npm install -g @railway/cli
    if ($LASTEXITCODE -ne 0) {
        Write-Host "`n✗ Failed to install Railway CLI" -ForegroundColor Red
        Write-Host "Please install manually: npm install -g @railway/cli" -ForegroundColor Yellow
        exit 1
    }
} else {
    Write-Host " ✓ Found" -ForegroundColor Green
}

# Login to Railway
Write-Host "`nStep 1: Login to Railway" -ForegroundColor Cyan
Write-Host "This will open your browser..." -ForegroundColor Yellow
railway login

if ($LASTEXITCODE -ne 0) {
    Write-Host "`n✗ Login failed" -ForegroundColor Red
    exit 1
}

Write-Host "✓ Logged in successfully`n" -ForegroundColor Green

# Initialize project
Write-Host "Step 2: Initialize Railway project" -ForegroundColor Cyan
railway init

if ($LASTEXITCODE -ne 0) {
    Write-Host "`n✗ Failed to initialize project" -ForegroundColor Red
    exit 1
}

# Add PostgreSQL
Write-Host "`nStep 3: Adding PostgreSQL database..." -ForegroundColor Cyan
railway add --plugin postgresql

if ($LASTEXITCODE -ne 0) {
    Write-Host "⚠ PostgreSQL setup may have failed, continuing..." -ForegroundColor Yellow
}

# Get Gemini API Key
Write-Host "`nStep 4: Environment Variables" -ForegroundColor Cyan
Write-Host "Please enter your Gemini API Key" -ForegroundColor Yellow
Write-Host "(Get it from: https://makersuite.google.com/app/apikey)" -ForegroundColor Gray
$geminiKey = Read-Host "Gemini API Key"

if ([string]::IsNullOrWhiteSpace($geminiKey)) {
    Write-Host "⚠ No API key provided, you'll need to set it later" -ForegroundColor Yellow
} else {
    Write-Host "Setting environment variables..." -ForegroundColor Cyan
    railway variables set GEMINI_API_KEY="$geminiKey"
    
    # Generate secret key
    $secretKey = -join ((48..57) + (65..90) + (97..122) | Get-Random -Count 32 | ForEach-Object {[char]$_})
    railway variables set SECRET_KEY="$secretKey"
    railway variables set DEBUG="False"
    railway variables set CORS_ORIGINS="*"
    railway variables set LOG_LEVEL="INFO"
    
    Write-Host "✓ Environment variables set`n" -ForegroundColor Green
}

# Deploy
Write-Host "Step 5: Deploying to Railway..." -ForegroundColor Cyan
railway up

if ($LASTEXITCODE -ne 0) {
    Write-Host "`n✗ Deployment failed" -ForegroundColor Red
    Write-Host "Check the error messages above and try again" -ForegroundColor Yellow
    exit 1
}

Write-Host "`n✓ Deployment successful!`n" -ForegroundColor Green

# Generate domain
Write-Host "Step 6: Generating public URL..." -ForegroundColor Cyan
railway domain

# Initialize database
Write-Host "`nStep 7: Initializing database..." -ForegroundColor Cyan
Write-Host "(This may take a minute)" -ForegroundColor Gray
railway run python backend/create_database.py

if ($LASTEXITCODE -eq 0) {
    Write-Host "✓ Database initialized`n" -ForegroundColor Green
} else {
    Write-Host "⚠ Database initialization may have failed" -ForegroundColor Yellow
    Write-Host "You can run this later: railway run python backend/create_database.py" -ForegroundColor Gray
}

# Success!
Write-Host "`n🎉 DEPLOYMENT COMPLETE!" -ForegroundColor Green
Write-Host "======================`n" -ForegroundColor Green

Write-Host "Your backend is now live!" -ForegroundColor Cyan
Write-Host "`nNext steps:" -ForegroundColor Yellow
Write-Host "1. Get your URL: railway domain" -ForegroundColor White
Write-Host "2. Test API: <your-url>/api/health" -ForegroundColor White
Write-Host "3. Deploy frontend to Vercel (see DEPLOY_RAILWAY.md)" -ForegroundColor White
Write-Host "`nUseful commands:" -ForegroundColor Yellow
Write-Host "- View logs: railway logs" -ForegroundColor White
Write-Host "- Open dashboard: railway open" -ForegroundColor White
Write-Host "- Check status: railway status" -ForegroundColor White

Write-Host "`nFor frontend deployment, see DEPLOY_RAILWAY.md section 10`n" -ForegroundColor Cyan
