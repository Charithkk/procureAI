# 🚀 DEPLOY TO RAILWAY - FASTEST OPTION

## Why Railway?
- ✅ Easiest deployment (one command)
- ✅ $5 free credit monthly
- ✅ Automatic database setup
- ✅ GitHub integration
- ✅ Built-in monitoring

## Prerequisites
1. GitHub account
2. Railway account: https://railway.app (sign up with GitHub)
3. Gemini API Key: https://makersuite.google.com/app/apikey
4. Railway CLI installed

## Quick Deploy (10 minutes)

### 1. Install Railway CLI

```powershell
# Using npm
npm install -g @railway/cli

# Or using PowerShell (run as admin)
iwr https://railway.app/install.ps1 | iex
```

### 2. Login to Railway

```powershell
railway login
```
This will open your browser to authenticate.

### 3. Push to GitHub

```powershell
cd c:\Users\nanir\OneDrive\Desktop\Projects\agentathon

# Initialize git (if not done)
git init
git add .
git commit -m "Ready for deployment"

# Push to GitHub (create repo first at github.com)
git remote add origin https://github.com/YOUR_USERNAME/procureai.git
git branch -M main
git push -u origin main
```

### 4. Create Railway Project

```powershell
# In your project directory
railway init

# Follow prompts:
# - "Create a new project" → Yes
# - Project name: procureai
```

### 5. Add PostgreSQL Database

```powershell
railway add --plugin postgresql
```

### 6. Deploy Backend

```powershell
# Create backend service
railway up

# Set environment variables
railway variables set GEMINI_API_KEY="your_gemini_api_key_here"
railway variables set SECRET_KEY="$(python -c 'import secrets; print(secrets.token_hex(32))')"
railway variables set DEBUG="False"
railway variables set QDRANT_HOST="localhost"
railway variables set QDRANT_PORT="6333"
railway variables set LOG_LEVEL="INFO"

# Railway automatically sets DATABASE_URL from PostgreSQL plugin
```

### 7. Configure Build (create railway.json)

The railway.json file has been created for you with proper configuration.

### 8. Deploy and Initialize

```powershell
# Push to deploy
git add .
git commit -m "Add Railway config"
git push

# Or deploy directly
railway up

# Once deployed, initialize database
railway run python backend/create_database.py
railway run python backend/seed_db.py
```

### 9. Get Your Backend URL

```powershell
# Generate public URL
railway domain

# Copy the URL (e.g., https://procureai-backend-production.up.railway.app)
```

### 10. Deploy Frontend

**Option A: Deploy to Vercel (Recommended for frontend)**

```powershell
# Install Vercel CLI
npm install -g vercel

# Deploy frontend
cd frontend
vercel

# Follow prompts, set environment variable:
# VITE_API_URL = your-railway-backend-url
```

**Option B: Deploy frontend to Railway too**

Create a new service:
```powershell
railway up --service frontend
```

## 🎉 You're Live!

Get your URLs:
```powershell
railway status
```

**Access your app:**
- Backend: Run `railway domain` to get URL
- API Docs: https://your-url.railway.app/api/docs
- Frontend: Your Vercel URL or second Railway service

## Update CORS Settings

After frontend is deployed:
1. Update CORS_ORIGINS environment variable:
   ```powershell
   railway variables set CORS_ORIGINS="https://your-frontend-url.vercel.app"
   ```

## Deploy Qdrant

**Option 1: Qdrant Cloud (Recommended)**
1. Sign up at https://cloud.qdrant.io
2. Create cluster (free tier available)
3. Update Railway variables:
   ```powershell
   railway variables set QDRANT_HOST="your-cluster.aws.cloud.qdrant.io"
   railway variables set QDRANT_API_KEY="your-api-key"
   ```

**Option 2: Deploy Qdrant on Railway**
```powershell
railway add --plugin qdrant
# Or use Docker template from Railway marketplace
```

## Useful Commands

```powershell
# View logs
railway logs

# Open in browser
railway open

# Check status
railway status

# SSH into container
railway shell

# View all variables
railway variables

# Link to different environment
railway environment
```

## Monitoring

View your project:
1. Go to https://railway.app
2. Click your project
3. See metrics, logs, and deployments

## Cost Estimate

- **Free tier**: $5 credit/month
- **Hobby plan**: $5/month (500 hours execution)
- **Pro plan**: $20/month (unlimited)

Your app will likely stay within free tier during development!

## Auto-Deploy Setup

Railway automatically deploys on git push:
```powershell
# Make changes
git add .
git commit -m "Update feature"
git push

# Railway deploys automatically!
```

## Troubleshooting

**Build fails:**
```powershell
railway logs --follow
```

**Database connection issues:**
```powershell
# Check DATABASE_URL is set
railway variables

# It should be automatically set by PostgreSQL plugin
```

**Need to restart:**
```powershell
railway restart
```

**Reset everything:**
```powershell
railway down
railway init
```

## Production Checklist

- [ ] Set DEBUG=False
- [ ] Use strong SECRET_KEY
- [ ] Set proper CORS_ORIGINS
- [ ] Enable Qdrant for RAG features
- [ ] Set up custom domain (optional)
- [ ] Enable monitoring
- [ ] Set up backups (Railway Pro)

---

## Even Faster: One-Click Deploy

Click this button (after pushing to GitHub):

[![Deploy on Railway](https://railway.app/button.svg)](https://railway.app/new/template)

Then select your repository and Railway will handle everything!
