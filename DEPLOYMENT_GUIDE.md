# Deployment Guide - ProcureAI Tender Management System

## Table of Contents
1. [Project Overview](#project-overview)
2. [Prerequisites](#prerequisites)
3. [Local Development Setup](#local-development-setup)
4. [Production Deployment Options](#production-deployment-options)
5. [Environment Configuration](#environment-configuration)
6. [Database Setup](#database-setup)
7. [Deployment Steps](#deployment-steps)

## Project Overview

This is a full-stack application for automated tender scraping and RAG-based search system:
- **Backend**: FastAPI (Python) with PostgreSQL database, Qdrant vector store, and LangGraph orchestration
- **Frontend**: React + Vite with TailwindCSS
- **Key Features**: Tender scraping, AI-powered chat, bid management, compliance checking

## Prerequisites

### Required Software
- **Python**: 3.9 or higher
- **Node.js**: 16.x or higher
- **PostgreSQL**: 14 or higher
- **Qdrant**: Vector database (Docker recommended)
- **Git**: For version control

### API Keys Required
- **Gemini API Key**: For AI/LLM functionality
- **PostgreSQL Database**: Local or cloud instance

## Local Development Setup

### 1. Clone and Setup Backend

```powershell
# Navigate to backend directory
cd backend

# Create virtual environment
python -m venv venv

# Activate virtual environment
.\venv\Scripts\Activate.ps1

# Install dependencies
pip install -r requirements.txt

# Create .env file (see Environment Configuration section)
# Copy .env.example to .env and fill in values
```

### 2. Setup Qdrant Vector Database

**Option A: Using Docker (Recommended)**
```powershell
docker run -p 6333:6333 -p 6334:6334 -v ${PWD}/qdrant_data:/qdrant/storage qdrant/qdrant
```

**Option B: Using Qdrant Cloud**
- Sign up at https://cloud.qdrant.io/
- Create a cluster
- Use the provided URL and API key in your .env file

### 3. Setup Frontend

```powershell
# Navigate to frontend directory
cd frontend

# Install dependencies
npm install

# Create .env file if needed for API endpoint configuration
```

### 4. Database Initialization

```powershell
cd backend

# Create database tables
python create_database.py

# Seed with initial data (optional)
python seed_db.py
```

### 5. Run the Application

**Terminal 1 - Backend:**
```powershell
cd backend
.\start.ps1
# Or manually:
# uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

**Terminal 2 - Frontend:**
```powershell
cd frontend
.\start.ps1
# Or manually:
# npm run dev
```

Access the application:
- Frontend: http://localhost:5173
- Backend API: http://localhost:8000
- API Docs: http://localhost:8000/api/docs

## Production Deployment Options

### Option 1: Cloud Platform (Recommended)

#### A. Deploy to Railway.app

**Backend Deployment:**
1. Create a Railway account at https://railway.app
2. Create a new project
3. Add PostgreSQL database from Railway marketplace
4. Deploy backend:
   ```bash
   railway init
   railway up
   ```
5. Set environment variables in Railway dashboard
6. Note the public URL for your backend

**Frontend Deployment:**
1. Build the frontend:
   ```powershell
   cd frontend
   npm run build
   ```
2. Deploy to Railway or Vercel/Netlify
3. Update API endpoint to point to Railway backend URL

#### B. Deploy to Render.com

**Backend (Web Service):**
1. Create account at https://render.com
2. New → Web Service
3. Connect GitHub repository
4. Configure:
   - Environment: Python 3
   - Build Command: `pip install -r backend/requirements.txt`
   - Start Command: `cd backend && uvicorn app.main:app --host 0.0.0.0 --port $PORT`
5. Add environment variables
6. Create PostgreSQL database in Render
7. Create Qdrant instance separately

**Frontend (Static Site):**
1. New → Static Site
2. Build Command: `cd frontend && npm install && npm run build`
3. Publish Directory: `frontend/dist`

#### C. Deploy to Google Cloud Platform

**Backend (Cloud Run):**
1. Create Dockerfile in backend/:
   ```dockerfile
   FROM python:3.11-slim
   
   WORKDIR /app
   
   COPY requirements.txt .
   RUN pip install --no-cache-dir -r requirements.txt
   
   COPY . .
   
   CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8080"]
   ```

2. Deploy:
   ```bash
   gcloud run deploy procureai-backend \
     --source . \
     --platform managed \
     --region us-central1 \
     --allow-unauthenticated
   ```

**Database:**
- Use Cloud SQL for PostgreSQL
- Use Qdrant Cloud for vector store

**Frontend:**
- Deploy to Firebase Hosting or Cloud Storage + Cloud CDN

#### D. Deploy to AWS

**Backend (Elastic Beanstalk or ECS):**
- Use Elastic Beanstalk for simpler deployment
- Or ECS with Fargate for containerized deployment

**Database:**
- RDS PostgreSQL for database
- Qdrant Cloud or self-hosted on EC2

**Frontend:**
- S3 + CloudFront for static hosting

### Option 2: VPS/Server Deployment

#### Using DigitalOcean/Linode/Vultr

1. **Provision Server:**
   - Ubuntu 22.04 LTS
   - Minimum 2GB RAM, 2 vCPUs

2. **Install Dependencies:**
   ```bash
   # Update system
   sudo apt update && sudo apt upgrade -y
   
   # Install Python
   sudo apt install python3.11 python3.11-venv python3-pip -y
   
   # Install Node.js
   curl -fsSL https://deb.nodesource.com/setup_18.x | sudo -E bash -
   sudo apt install nodejs -y
   
   # Install PostgreSQL
   sudo apt install postgresql postgresql-contrib -y
   
   # Install Nginx
   sudo apt install nginx -y
   
   # Install Docker (for Qdrant)
   curl -fsSL https://get.docker.com -o get-docker.sh
   sudo sh get-docker.sh
   ```

3. **Setup Application:**
   ```bash
   # Clone repository
   git clone <your-repo-url> /var/www/procureai
   cd /var/www/procureai
   
   # Setup backend
   cd backend
   python3.11 -m venv venv
   source venv/bin/activate
   pip install -r requirements.txt
   
   # Setup frontend
   cd ../frontend
   npm install
   npm run build
   ```

4. **Configure Services:**
   
   **Backend Service (systemd):**
   Create `/etc/systemd/system/procureai-backend.service`:
   ```ini
   [Unit]
   Description=ProcureAI Backend
   After=network.target postgresql.service
   
   [Service]
   User=www-data
   WorkingDirectory=/var/www/procureai/backend
   Environment="PATH=/var/www/procureai/backend/venv/bin"
   ExecStart=/var/www/procureai/backend/venv/bin/uvicorn app.main:app --host 0.0.0.0 --port 8000
   Restart=always
   
   [Install]
   WantedBy=multi-user.target
   ```
   
   **Qdrant Service (Docker):**
   ```bash
   docker run -d \
     --name qdrant \
     -p 6333:6333 \
     -v /var/lib/qdrant:/qdrant/storage \
     --restart always \
     qdrant/qdrant
   ```

5. **Configure Nginx:**
   
   Create `/etc/nginx/sites-available/procureai`:
   ```nginx
   server {
       listen 80;
       server_name your-domain.com;
       
       # Frontend
       location / {
           root /var/www/procureai/frontend/dist;
           try_files $uri $uri/ /index.html;
       }
       
       # Backend API
       location /api {
           proxy_pass http://localhost:8000;
           proxy_set_header Host $host;
           proxy_set_header X-Real-IP $remote_addr;
           proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
           proxy_set_header X-Forwarded-Proto $scheme;
       }
   }
   ```
   
   Enable site:
   ```bash
   sudo ln -s /etc/nginx/sites-available/procureai /etc/nginx/sites-enabled/
   sudo nginx -t
   sudo systemctl restart nginx
   ```

6. **SSL Certificate (Let's Encrypt):**
   ```bash
   sudo apt install certbot python3-certbot-nginx -y
   sudo certbot --nginx -d your-domain.com
   ```

7. **Start Services:**
   ```bash
   sudo systemctl enable procureai-backend
   sudo systemctl start procureai-backend
   sudo systemctl status procureai-backend
   ```

## Environment Configuration

### Backend .env File

Create `backend/.env`:
```env
# Database
DATABASE_URL=postgresql://username:password@localhost:5432/procureai

# Qdrant Vector Database
QDRANT_HOST=localhost
QDRANT_PORT=6333
QDRANT_API_KEY=

# Gemini API (Required)
GEMINI_API_KEY=your_gemini_api_key_here

# Application
SECRET_KEY=your-secret-key-change-in-production
DEBUG=False
CORS_ORIGINS=https://your-frontend-domain.com

# File Upload
MAX_UPLOAD_SIZE=52428800
UPLOAD_DIR=./uploads

# Logging
LOG_LEVEL=INFO
```

### Frontend Environment (if needed)

Create `frontend/.env`:
```env
VITE_API_URL=http://localhost:8000
# Or in production:
# VITE_API_URL=https://your-backend-domain.com
```

## Database Setup

### PostgreSQL Configuration

1. **Create Database:**
   ```sql
   CREATE DATABASE procureai;
   CREATE USER procureai_user WITH PASSWORD 'secure_password';
   GRANT ALL PRIVILEGES ON DATABASE procureai TO procureai_user;
   ```

2. **Run Migrations:**
   ```powershell
   cd backend
   python create_database.py
   ```

3. **Seed Data (Optional):**
   ```powershell
   python seed_db.py
   ```

## Deployment Steps

### Pre-Deployment Checklist

- [ ] Update all environment variables for production
- [ ] Change DEBUG=False in backend config
- [ ] Update CORS_ORIGINS to production domains
- [ ] Change SECRET_KEY to a secure random string
- [ ] Setup SSL/HTTPS certificates
- [ ] Configure firewall rules
- [ ] Setup database backups
- [ ] Setup monitoring and logging
- [ ] Test all API endpoints
- [ ] Test frontend-backend connectivity

### Deployment Commands

**Backend:**
```powershell
# Build/prepare
cd backend
pip install -r requirements.txt

# Database migration
python create_database.py

# Start production server
uvicorn app.main:app --host 0.0.0.0 --port 8000 --workers 4
```

**Frontend:**
```powershell
cd frontend
npm install
npm run build
# Output will be in frontend/dist/
```

### Post-Deployment

1. **Test the Application:**
   - Access frontend URL
   - Test user registration/login
   - Test tender scraping functionality
   - Test chat/RAG functionality
   - Test bid submission

2. **Monitor Logs:**
   ```bash
   # Backend logs
   tail -f /var/log/procureai/backend.log
   
   # Nginx logs
   tail -f /var/log/nginx/access.log
   tail -f /var/log/nginx/error.log
   ```

3. **Setup Monitoring:**
   - Use tools like Sentry for error tracking
   - Setup Uptime Robot or similar for uptime monitoring
   - Configure log aggregation (e.g., Datadog, New Relic)

## Troubleshooting

### Common Issues

**Issue: Database connection errors**
- Verify DATABASE_URL is correct
- Check PostgreSQL is running
- Verify firewall allows database connections

**Issue: Qdrant connection errors**
- Ensure Qdrant is running on specified port
- Check QDRANT_HOST and QDRANT_PORT settings
- Verify network connectivity

**Issue: CORS errors**
- Update CORS_ORIGINS in backend .env
- Restart backend service

**Issue: Frontend can't reach backend**
- Verify VITE_API_URL in frontend
- Check nginx proxy configuration
- Verify backend is running and accessible

## Security Considerations

1. **Never commit .env files** - Add to .gitignore
2. **Use strong SECRET_KEY** - Generate with `openssl rand -hex 32`
3. **Enable HTTPS** - Use Let's Encrypt or cloud provider SSL
4. **Restrict CORS** - Only allow specific domains in production
5. **Secure database** - Use strong passwords, restrict network access
6. **Regular updates** - Keep dependencies updated
7. **Backup strategy** - Regular database and file backups

## Scaling Considerations

- **Load Balancing**: Use nginx, HAProxy, or cloud load balancers
- **Database**: Consider read replicas for scaling reads
- **Caching**: Add Redis for session/data caching
- **CDN**: Use CloudFlare or similar for static assets
- **Worker Processes**: Adjust uvicorn workers based on CPU cores

## Support and Maintenance

- **Backup Schedule**: Daily database backups
- **Update Schedule**: Monthly dependency updates
- **Monitoring**: 24/7 uptime monitoring
- **Logs**: Centralized logging with retention policy

---

For questions or issues, refer to the project documentation or create an issue in the repository.
