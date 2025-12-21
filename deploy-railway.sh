#!/bin/bash
# Quick Deploy to Railway (Linux/Mac version)

echo "🚀 Quick Deploy to Railway"
echo "==========================="
echo ""

# Check if Railway CLI is installed
echo -n "Checking Railway CLI..."
if ! command -v railway &> /dev/null; then
    echo " Not found!"
    echo ""
    echo "Installing Railway CLI..."
    npm install -g @railway/cli
    if [ $? -ne 0 ]; then
        echo ""
        echo "✗ Failed to install Railway CLI"
        echo "Please install manually: npm install -g @railway/cli"
        exit 1
    fi
else
    echo " ✓ Found"
fi

# Login to Railway
echo ""
echo "Step 1: Login to Railway"
echo "This will open your browser..."
railway login

if [ $? -ne 0 ]; then
    echo ""
    echo "✗ Login failed"
    exit 1
fi

echo "✓ Logged in successfully"
echo ""

# Initialize project
echo "Step 2: Initialize Railway project"
railway init

if [ $? -ne 0 ]; then
    echo ""
    echo "✗ Failed to initialize project"
    exit 1
fi

# Add PostgreSQL
echo ""
echo "Step 3: Adding PostgreSQL database..."
railway add --plugin postgresql

# Get Gemini API Key
echo ""
echo "Step 4: Environment Variables"
echo "Please enter your Gemini API Key"
echo "(Get it from: https://makersuite.google.com/app/apikey)"
read -p "Gemini API Key: " gemini_key

if [ -z "$gemini_key" ]; then
    echo "⚠ No API key provided, you'll need to set it later"
else
    echo "Setting environment variables..."
    railway variables set GEMINI_API_KEY="$gemini_key"
    
    # Generate secret key
    secret_key=$(python3 -c 'import secrets; print(secrets.token_hex(32))')
    railway variables set SECRET_KEY="$secret_key"
    railway variables set DEBUG="False"
    railway variables set CORS_ORIGINS="*"
    railway variables set LOG_LEVEL="INFO"
    
    echo "✓ Environment variables set"
    echo ""
fi

# Deploy
echo "Step 5: Deploying to Railway..."
railway up

if [ $? -ne 0 ]; then
    echo ""
    echo "✗ Deployment failed"
    echo "Check the error messages above and try again"
    exit 1
fi

echo ""
echo "✓ Deployment successful!"
echo ""

# Generate domain
echo "Step 6: Generating public URL..."
railway domain

# Initialize database
echo ""
echo "Step 7: Initializing database..."
echo "(This may take a minute)"
railway run python backend/create_database.py

if [ $? -eq 0 ]; then
    echo "✓ Database initialized"
    echo ""
else
    echo "⚠ Database initialization may have failed"
    echo "You can run this later: railway run python backend/create_database.py"
fi

# Success!
echo ""
echo "🎉 DEPLOYMENT COMPLETE!"
echo "======================"
echo ""

echo "Your backend is now live!"
echo ""
echo "Next steps:"
echo "1. Get your URL: railway domain"
echo "2. Test API: <your-url>/api/health"
echo "3. Deploy frontend to Vercel (see DEPLOY_RAILWAY.md)"
echo ""
echo "Useful commands:"
echo "- View logs: railway logs"
echo "- Open dashboard: railway open"
echo "- Check status: railway status"
echo ""
echo "For frontend deployment, see DEPLOY_RAILWAY.md section 10"
echo ""
