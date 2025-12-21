# ProcureAI Deployment Guide

Complete guide to deploy your ProcureAI application with both frontend and backend.

---

## Table of Contents
1. [Prerequisites](#prerequisites)
2. [Deployment Option 1: Vercel (Frontend) + Render (Backend)](#option-1-vercel--render-recommended)
3. [Deployment Option 2: Railway (Full Stack)](#option-2-railway-full-stack)
4. [Deployment Option 3: AWS (Production-Ready)](#option-3-aws-ec2-production)
5. [Deployment Option 4: DigitalOcean (Droplet)](#option-4-digitalocean)
6. [Environment Configuration](#environment-configuration)

---

## Prerequisites

### Before Deployment
1. **GitHub Repository**: Push your code to GitHub
   ```bash
   cd C:\Users\nanir\OneDrive\Desktop\Projects\agentathon
   git init
   git add .
   git commit -m "Initial commit - ProcureAI application"
   git branch -M main
   git remote add origin https://github.com/YOUR_USERNAME/procureai.git
   git push -u origin main
   ```

2. **Environment Variables Ready**
   - Google API Key (for Gemini)
   - PostgreSQL connection string
   - Any other API keys

3. **Test Locally**
   - Ensure backend runs: `cd backend && uvicorn app.main:app --reload`
   - Ensure frontend runs: `cd frontend && npm run dev`

---

## Option 1: Vercel + Render (Recommended)

**Best for**: Quick deployment, free tier available, easy setup
**Cost**: Free for small projects

### Step 1: Deploy Backend on Render

1. **Sign up at [Render.com](https://render.com)**

2. **Create New PostgreSQL Database**
   - Click "New +" → "PostgreSQL"
   - Name: `procureai-db`
   - Region: Choose closest to you
   - Plan: Free
   - Click "Create Database"
   - **SAVE** the connection string shown (format: `postgresql://user:password@host:5432/dbname`)

3. **Create New Web Service for Backend**
   - Click "New +" → "Web Service"
   - Connect your GitHub repository
   - Select the repository: `procureai`
   - Configure:
     ```
     Name: procureai-backend
     Region: Same as database
     Branch: main
     Root Directory: backend
     Runtime: Python 3
     Build Command: pip install -r requirements.txt
     Start Command: uvicorn app.main:app --host 0.0.0.0 --port $PORT
     ```

4. **Add Environment Variables** (in Render dashboard)
   ```
   DATABASE_URL=<your-postgres-connection-string>
   GOOGLE_API_KEY=<your-gemini-api-key>
   ENVIRONMENT=production
   ```

5. **Deploy**
   - Click "Create Web Service"
   - Wait 5-10 minutes for deployment
   - Note your backend URL: `https://procureai-backend.onrender.com`

### Step 2: Deploy Frontend on Vercel

1. **Sign up at [Vercel.com](https://vercel.com)**

2. **Import Project**
   - Click "Add New" → "Project"
   - Import your GitHub repository
   - Select the repository

3. **Configure Build Settings**
   ```
   Framework Preset: Vite
   Root Directory: frontend
   Build Command: npm run build
   Output Directory: dist
   Install Command: npm install
   ```

4. **Add Environment Variable**
   - Go to Settings → Environment Variables
   - Add:
     ```
     VITE_API_URL=https://procureai-backend.onrender.com
     ```

5. **Deploy**
   - Click "Deploy"
   - Your site will be live at: `https://procureai.vercel.app`

### Step 3: Update CORS in Backend

Update `backend/app/main.py`:
```python
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "https://procureai.vercel.app",
        "https://*.vercel.app",  # For preview deployments
        "http://localhost:5173",  # For local development
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
```

Push changes to GitHub - Render will auto-deploy.

---

## Option 2: Railway (Full Stack)

**Best for**: Single platform, easy management
**Cost**: $5/month minimum

### Step 1: Deploy to Railway

1. **Sign up at [Railway.app](https://railway.app)**

2. **Create New Project**
   - Click "New Project"
   - Select "Deploy from GitHub repo"
   - Connect and select your repository

3. **Add PostgreSQL Database**
   - Click "New" → "Database" → "PostgreSQL"
   - Railway automatically provisions the database

4. **Deploy Backend**
   - Click "New" → "GitHub Repo"
   - Select your repo
   - Configure:
     ```
     Root Directory: backend
     Build Command: pip install -r requirements.txt
     Start Command: uvicorn app.main:app --host 0.0.0.0 --port $PORT
     ```
   - Add environment variables:
     ```
     DATABASE_URL=${{Postgres.DATABASE_URL}}
     GOOGLE_API_KEY=<your-key>
     ```

5. **Deploy Frontend**
   - Click "New" → "GitHub Repo" again
   - Same repository
   - Configure:
     ```
     Root Directory: frontend
     Build Command: npm run build && npm install -g serve
     Start Command: serve -s dist -p $PORT
     ```
   - Add environment variable:
     ```
     VITE_API_URL=${{backend.url}}
     ```

6. **Generate Domains**
   - Click on each service → Settings → Generate Domain
   - Note your URLs

---

## Option 3: AWS EC2 (Production)

**Best for**: Full control, scalable production deployment
**Cost**: ~$10-50/month depending on instance size

### Step 1: Set Up EC2 Instance

1. **Create EC2 Instance**
   - Go to AWS Console → EC2
   - Launch Instance
   - Choose: Ubuntu Server 22.04 LTS
   - Instance type: t2.medium (2 vCPU, 4GB RAM)
   - Configure security group:
     - SSH (22) - Your IP
     - HTTP (80) - Anywhere
     - HTTPS (443) - Anywhere
     - Custom TCP (8000) - Anywhere (temporarily)

2. **Connect to Instance**
   ```bash
   ssh -i your-key.pem ubuntu@your-ec2-ip
   ```

### Step 2: Install Dependencies

```bash
# Update system
sudo apt update && sudo apt upgrade -y

# Install Node.js
curl -fsSL https://deb.nodesource.com/setup_18.x | sudo -E bash -
sudo apt install -y nodejs

# Install Python 3.11
sudo apt install -y python3.11 python3.11-venv python3-pip

# Install PostgreSQL
sudo apt install -y postgresql postgresql-contrib

# Install Nginx
sudo apt install -y nginx

# Install PM2 (process manager)
sudo npm install -g pm2
```

### Step 3: Set Up Database

```bash
# Configure PostgreSQL
sudo -u postgres psql
```

In PostgreSQL:
```sql
CREATE DATABASE procureai;
CREATE USER procureai_user WITH PASSWORD 'your_secure_password';
GRANT ALL PRIVILEGES ON DATABASE procureai TO procureai_user;
\q
```

### Step 4: Deploy Backend

```bash
# Clone repository
cd /home/ubuntu
git clone https://github.com/YOUR_USERNAME/procureai.git
cd procureai/backend

# Create virtual environment
python3.11 -m venv venv
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Create .env file
nano .env
```

Add to `.env`:
```env
DATABASE_URL=postgresql://procureai_user:your_secure_password@localhost:5432/procureai
GOOGLE_API_KEY=your_gemini_key
ENVIRONMENT=production
```

```bash
# Start with PM2
pm2 start "uvicorn app.main:app --host 0.0.0.0 --port 8000" --name procureai-backend
pm2 save
pm2 startup
```

### Step 5: Deploy Frontend

```bash
cd /home/ubuntu/procureai/frontend

# Create .env file
nano .env
```

Add:
```env
VITE_API_URL=http://your-ec2-ip:8000
```

```bash
# Install and build
npm install
npm run build

# Move build to nginx
sudo rm -rf /var/www/html/*
sudo cp -r dist/* /var/www/html/
```

### Step 6: Configure Nginx

```bash
sudo nano /etc/nginx/sites-available/procureai
```

Add:
```nginx
server {
    listen 80;
    server_name your-domain.com;  # or EC2 public IP

    # Frontend
    location / {
        root /var/www/html;
        try_files $uri $uri/ /index.html;
    }

    # Backend API
    location /api {
        proxy_pass http://localhost:8000;
        proxy_http_version 1.1;
        proxy_set_header Upgrade $http_upgrade;
        proxy_set_header Connection 'upgrade';
        proxy_set_header Host $host;
        proxy_cache_bypass $http_upgrade;
    }
}
```

```bash
# Enable site
sudo ln -s /etc/nginx/sites-available/procureai /etc/nginx/sites-enabled/
sudo nginx -t
sudo systemctl restart nginx
```

### Step 7: Set Up SSL (Optional but Recommended)

```bash
# Install Certbot
sudo apt install -y certbot python3-certbot-nginx

# Get certificate (requires domain name)
sudo certbot --nginx -d your-domain.com -d www.your-domain.com
```

---

## Option 4: DigitalOcean

**Best for**: Simple VPS with good documentation
**Cost**: $6-12/month

### Quick Setup

1. **Create Droplet**
   - Go to DigitalOcean
   - Create Droplet
   - Choose: Ubuntu 22.04
   - Size: Basic $6/month plan
   - Add SSH key

2. **Follow AWS Steps 2-7** (same process)

3. **Or Use App Platform (easier)**
   - DigitalOcean App Platform works similar to Railway
   - Auto-deploys from GitHub
   - Manages SSL automatically

---

## Environment Configuration

### Backend `.env` (Production)
```env
# Database
DATABASE_URL=postgresql://user:password@host:5432/dbname

# API Keys
GOOGLE_API_KEY=your_gemini_api_key

# Environment
ENVIRONMENT=production
DEBUG=False
LOG_LEVEL=INFO

# CORS (update with your domain)
ALLOWED_ORIGINS=https://your-frontend-domain.com
```

### Frontend `.env` (Production)
```env
VITE_API_URL=https://your-backend-domain.com
```

---

## Post-Deployment Checklist

- [ ] Backend API accessible at `/api/docs`
- [ ] Frontend loads without errors
- [ ] Database connection working
- [ ] CORS configured correctly
- [ ] Environment variables set
- [ ] SSL certificate installed (for custom domain)
- [ ] PM2/process manager running (for VPS)
- [ ] Automatic deployments set up (for Vercel/Render)
- [ ] Error logging configured
- [ ] Backup strategy in place

---

## Cost Comparison

| Platform | Backend | Database | Frontend | Total/Month |
|----------|---------|----------|----------|-------------|
| Vercel + Render | Free | Free | Free | **$0** |
| Railway | $5 | Included | $5 | **$10** |
| AWS EC2 | $10 | Included | Included | **$10-20** |
| DigitalOcean | $6 | Included | Included | **$6-12** |

---

## Recommended Choice

**For Quick Demo/Testing**: 
→ **Vercel + Render (Free tier)**

**For Production**:
→ **Railway** (easiest managed solution)
→ **AWS EC2** (most control and scalability)

---

## Need Help?

Common issues:
- **CORS errors**: Update `allow_origins` in `backend/app/main.py`
- **Database connection failed**: Check DATABASE_URL format
- **Frontend 404**: Ensure build output is in correct directory
- **API not responding**: Check backend logs for errors

---

## Quick Deploy Commands

### Update and redeploy after changes:
```bash
# Push to GitHub
git add .
git commit -m "Your changes"
git push origin main

# Vercel/Render/Railway will auto-deploy
# For manual VPS deployment:
ssh ubuntu@your-server
cd procureai
git pull
cd backend && pm2 restart procureai-backend
cd ../frontend && npm run build && sudo cp -r dist/* /var/www/html/
```

---

**Your application is now ready for deployment! Choose the option that best fits your needs and budget.** 🚀
