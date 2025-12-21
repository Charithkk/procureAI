# 🚀 DEPLOY NOW - Choose Your Path

## ⚡ Fastest Options (Recommended)

### Option 1: Railway (10 minutes) ⭐ EASIEST
**Best for**: Quick deployment, simple setup
- ✅ One-command deployment
- ✅ $5/month free credit
- ✅ Auto database setup
- ✅ Great developer experience

**[→ Follow DEPLOY_RAILWAY.md](DEPLOY_RAILWAY.md)**

```powershell
npm install -g @railway/cli
railway login
railway init
railway up
```

### Option 2: Render.com (15 minutes) ⭐ MOST FREE
**Best for**: Free hosting, no credit card needed
- ✅ Generous free tier
- ✅ Easy PostgreSQL setup
- ✅ Automatic HTTPS
- ✅ Git-based deployment

**[→ Follow DEPLOY_RENDER.md](DEPLOY_RENDER.md)**

---

## 🎯 Quick Decision Guide

**Choose Railway if you want:**
- Fastest deployment (literally one command)
- Best developer experience
- Don't mind $5/month after free credit

**Choose Render if you want:**
- Completely free hosting
- No credit card required
- Traditional deployment workflow

**Choose Docker/VPS if you want:**
- Full control
- Self-hosting
- Custom infrastructure

---

## 📋 Pre-Deployment Checklist

Before deploying, make sure you have:

1. **Gemini API Key** (Required)
   - Get it: https://makersuite.google.com/app/apikey
   - Free tier: 60 requests/minute

2. **GitHub Account**
   - Sign up: https://github.com

3. **Code Pushed to GitHub**
   ```powershell
   git init
   git add .
   git commit -m "Initial commit"
   git remote add origin https://github.com/YOUR_USERNAME/REPO.git
   git push -u origin main
   ```

4. **Choose Platform** (Railway or Render)

---

## 🚀 Step-by-Step: Railway (Recommended)

### 1. Install Railway CLI
```powershell
npm install -g @railway/cli
```

### 2. Login
```powershell
railway login
```

### 3. Deploy
```powershell
cd c:\Users\nanir\OneDrive\Desktop\Projects\agentathon
railway init
railway add --plugin postgresql
railway up
```

### 4. Set Environment Variables
```powershell
railway variables set GEMINI_API_KEY="your_key_here"
railway variables set SECRET_KEY="$(python -c 'import secrets; print(secrets.token_hex(32))')"
railway variables set DEBUG="False"
railway variables set CORS_ORIGINS="*"
```

### 5. Initialize Database
```powershell
railway run python backend/create_database.py
```

### 6. Get Your URL
```powershell
railway domain
```

**Done! 🎉** Your backend is live!

### 7. Deploy Frontend (to Vercel)
```powershell
npm install -g vercel
cd frontend
vercel
# Set VITE_API_URL to your Railway backend URL
```

---

## 🚀 Step-by-Step: Render.com

### 1. Push to GitHub (if not done)
```powershell
git push
```

### 2. Sign Up
- Go to https://render.com
- Sign up with GitHub

### 3. Create Database
- New → PostgreSQL
- Name: `procureai-db`
- Plan: Free
- Copy Internal Database URL

### 4. Create Backend Service
- New → Web Service
- Connect repository
- Root Directory: `backend`
- Build: `pip install -r requirements.txt`
- Start: `uvicorn app.main:app --host 0.0.0.0 --port $PORT`
- Add environment variables (see DEPLOY_RENDER.md)

### 5. Create Frontend Service
- New → Static Site
- Root Directory: `frontend`
- Build: `npm install && npm run build`
- Publish: `dist`

**Done! 🎉** Both services will auto-deploy!

---

## 📊 Cost Comparison

| Platform | Free Tier | After Free | Best For |
|----------|-----------|------------|----------|
| **Railway** | $5 credit/month | $5-20/month | Fastest deploy |
| **Render** | Forever free* | $7/month per service | Budget-friendly |
| **Vercel** (frontend only) | Forever free | $20/month | Best for React |
| **Heroku** | No longer free | $7/month | Legacy apps |

*Render free tier has limitations (sleeps after inactivity)

---

## 🔧 What's Included

I've created these files for you:

- ✅ [DEPLOY_RAILWAY.md](DEPLOY_RAILWAY.md) - Railway deployment guide
- ✅ [DEPLOY_RENDER.md](DEPLOY_RENDER.md) - Render deployment guide  
- ✅ [DEPLOYMENT_GUIDE.md](DEPLOYMENT_GUIDE.md) - Complete guide (all options)
- ✅ [QUICK_START.md](QUICK_START.md) - Local development
- ✅ [docker-compose.yml](docker-compose.yml) - Docker setup
- ✅ [railway.json](railway.json) - Railway config
- ✅ [backend/Dockerfile](backend/Dockerfile) - Production Docker image
- ✅ [.github/workflows/deploy.yml](.github/workflows/deploy.yml) - CI/CD

---

## 🆘 Need Help?

**Common Issues:**

1. **"Module not found" errors**
   - Check requirements.txt includes all dependencies
   - Verify build command is correct

2. **Database connection fails**
   - Use Internal Database URL (not External)
   - Check DATABASE_URL format

3. **CORS errors**
   - Update CORS_ORIGINS with your frontend URL
   - Include https:// in the URL

4. **Frontend can't reach backend**
   - Verify VITE_API_URL is set correctly
   - Check backend is running (not sleeping on free tier)

**Get Help:**
- Check platform docs: Railway Docs / Render Docs
- Check deployment logs in platform dashboard
- Test backend: `https://your-url/api/health`

---

## 🎯 My Recommendation

**For this project, I recommend Railway:**

1. Fastest to deploy (10 minutes total)
2. Better developer experience
3. Easy database setup
4. Good for MVP/demo
5. Can easily migrate later

**Command sequence:**
```powershell
npm install -g @railway/cli
railway login
railway init
railway add --plugin postgresql
railway up
railway variables set GEMINI_API_KEY="your_key"
railway domain
```

Then deploy frontend to Vercel (free forever).

---

## ✅ Ready to Deploy?

Pick your platform and follow the guide:
- **→ [Railway Guide](DEPLOY_RAILWAY.md)** (Fastest)
- **→ [Render Guide](DEPLOY_RENDER.md)** (Most Free)
- **→ [Full Guide](DEPLOYMENT_GUIDE.md)** (All Options)

Good luck! 🚀
