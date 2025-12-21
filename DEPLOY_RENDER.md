# 🚀 DEPLOY TO RENDER.COM - EASIEST OPTION

## Why Render?
- ✅ Free tier available
- ✅ Automatic HTTPS
- ✅ Git-based deployment
- ✅ Easy PostgreSQL setup
- ✅ No credit card needed for free tier

## Prerequisites
1. GitHub account
2. Gemini API Key: https://makersuite.google.com/app/apikey

## Step-by-Step Deployment (15 minutes)

### 1. Push Code to GitHub

```powershell
# Initialize git if not already done
cd c:\Users\nanir\OneDrive\Desktop\Projects\agentathon
git init
git add .
git commit -m "Initial commit for deployment"

# Create a new repository on GitHub, then:
git remote add origin https://github.com/YOUR_USERNAME/YOUR_REPO_NAME.git
git branch -M main
git push -u origin main
```

### 2. Deploy Backend to Render

**A. Create PostgreSQL Database:**
1. Go to https://render.com (sign up if needed)
2. Click "New" → "PostgreSQL"
3. Name: `procureai-db`
4. Region: Choose closest to you
5. Plan: Free
6. Click "Create Database"
7. **Save the Internal Database URL** (starts with postgres://)

**B. Create Web Service for Backend:**
1. Click "New" → "Web Service"
2. Connect your GitHub repository
3. Configure:
   - **Name**: `procureai-backend`
   - **Region**: Same as database
   - **Branch**: `main`
   - **Root Directory**: `backend`
   - **Runtime**: `Python 3`
   - **Build Command**: `pip install -r requirements.txt`
   - **Start Command**: `uvicorn app.main:app --host 0.0.0.0 --port $PORT`
   - **Plan**: Free

4. **Add Environment Variables** (click "Advanced" → "Add Environment Variable"):
   ```
   DATABASE_URL = [paste your Internal Database URL from step A]
   GEMINI_API_KEY = [your Gemini API key]
   SECRET_KEY = [generate with: python -c "import secrets; print(secrets.token_hex(32))"]
   DEBUG = False
   CORS_ORIGINS = https://YOUR-FRONTEND-URL.onrender.com,https://procureai-frontend.onrender.com
   QDRANT_HOST = localhost
   QDRANT_PORT = 6333
   LOG_LEVEL = INFO
   ```

5. Click "Create Web Service"
6. **Wait for deployment** (5-10 minutes)
7. **Copy your backend URL** (e.g., https://procureai-backend.onrender.com)

**C. Initialize Database:**
1. After backend is deployed, go to Shell tab
2. Run:
   ```bash
   python create_database.py
   python seed_db.py
   ```

### 3. Deploy Frontend to Render

1. Click "New" → "Static Site"
2. Connect same GitHub repository
3. Configure:
   - **Name**: `procureai-frontend`
   - **Branch**: `main`
   - **Root Directory**: `frontend`
   - **Build Command**: `npm install && npm run build`
   - **Publish Directory**: `dist`

4. **Add Environment Variable**:
   ```
   VITE_API_URL = https://YOUR-BACKEND-URL.onrender.com
   ```
   (Use the backend URL from step 2)

5. Click "Create Static Site"
6. Wait for deployment (3-5 minutes)

### 4. Update CORS

Go back to your backend service → Environment:
- Update `CORS_ORIGINS` to include your frontend URL:
  ```
  https://procureai-frontend.onrender.com,https://YOUR-ACTUAL-FRONTEND-URL.onrender.com
  ```
- Click "Save Changes" (backend will redeploy)

### 5. Setup Qdrant Cloud (Vector Database)

**Option A: Qdrant Cloud (Recommended)**
1. Go to https://cloud.qdrant.io
2. Sign up (free tier available)
3. Create a cluster
4. Copy your cluster URL and API key
5. Update backend environment variables on Render:
   ```
   QDRANT_HOST = [your-cluster-url].aws.cloud.qdrant.io
   QDRANT_PORT = 6333
   QDRANT_API_KEY = [your-api-key]
   ```

**Option B: Run without Qdrant (Limited functionality)**
- Skip this step, but RAG/chat features won't work

## 🎉 You're Live!

**Your URLs:**
- Frontend: https://procureai-frontend.onrender.com
- Backend API: https://procureai-backend.onrender.com
- API Docs: https://procureai-backend.onrender.com/api/docs

## Important Notes

⚠️ **Free Tier Limitations:**
- Services sleep after 15 minutes of inactivity
- First request after sleep takes 30-60 seconds
- Database: 90 days free, then $7/month

💡 **Upgrade for Production:**
- Backend: $7/month (no sleep, better performance)
- Database: $7/month (persistent)
- Frontend: Always free

## Troubleshooting

**Backend won't start:**
- Check environment variables are set correctly
- Check build logs for errors
- Verify DATABASE_URL format

**Frontend can't reach backend:**
- Check VITE_API_URL in frontend environment
- Verify CORS_ORIGINS includes frontend URL
- Check backend is running (not sleeping)

**Database connection errors:**
- Use Internal Database URL (not External)
- Verify DATABASE_URL includes all connection parameters

## Update Your App

```powershell
# Make changes to code
git add .
git commit -m "Update features"
git push

# Render will automatically redeploy!
```

---

## Alternative: Deploy to Railway (Even Easier!)

See [DEPLOY_RAILWAY.md](DEPLOY_RAILWAY.md) for Railway deployment

## Need Help?

- Render Docs: https://render.com/docs
- Check backend logs in Render dashboard
- Test API: https://your-backend-url.onrender.com/api/health
