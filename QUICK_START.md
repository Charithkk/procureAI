# Quick Start Guide

This guide will help you get the ProcureAI system running locally in minutes.

## Prerequisites

- Python 3.9+
- Node.js 16+
- PostgreSQL 14+
- Git

## Option 1: Docker Compose (Easiest)

1. **Install Docker Desktop** (if not already installed)
   - Download from https://www.docker.com/products/docker-desktop

2. **Clone and Setup**
   ```powershell
   cd c:\Users\nanir\OneDrive\Desktop\Projects\agentathon
   
   # Create .env file
   echo "GEMINI_API_KEY=your_api_key_here" > .env
   
   # Start all services
   docker-compose up -d
   ```

3. **Access the Application**
   - Frontend: http://localhost:5173
   - Backend API: http://localhost:8000/api/docs
   - Qdrant Dashboard: http://localhost:6333/dashboard

4. **Initialize Database**
   ```powershell
   docker-compose exec backend python create_database.py
   docker-compose exec backend python seed_db.py
   ```

## Option 2: Manual Setup (Current Method)

### Step 1: Setup Backend

```powershell
# Navigate to backend
cd backend

# Create virtual environment
python -m venv venv
.\venv\Scripts\Activate.ps1

# Install dependencies
pip install -r requirements.txt

# Copy environment file
copy .env.example .env

# Edit .env and add your GEMINI_API_KEY
notepad .env
```

### Step 2: Start Qdrant (Docker)

```powershell
docker run -d -p 6333:6333 -p 6334:6334 -v ${PWD}/qdrant_data:/qdrant/storage --name qdrant qdrant/qdrant
```

Or download Qdrant from https://qdrant.tech/documentation/guides/installation/

### Step 3: Setup PostgreSQL

**Option A: Install PostgreSQL locally**
- Download from https://www.postgresql.org/download/windows/
- Create database:
  ```sql
  CREATE DATABASE procureai;
  ```

**Option B: Use Docker**
```powershell
docker run -d `
  --name postgres `
  -e POSTGRES_PASSWORD=password `
  -e POSTGRES_DB=procureai `
  -p 5432:5432 `
  postgres:15-alpine
```

### Step 4: Initialize Database

```powershell
cd backend
python create_database.py
python seed_db.py  # Optional: adds sample data
```

### Step 5: Start Backend

```powershell
cd backend
.\start.ps1
# Or manually:
# uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

Backend will run at http://localhost:8000

### Step 6: Setup Frontend

Open a new terminal:

```powershell
cd frontend
npm install
.\start.ps1
# Or manually:
# npm run dev
```

Frontend will run at http://localhost:5173

## Verify Installation

1. **Check Backend Health**
   - Open: http://localhost:8000/api/docs
   - You should see the API documentation

2. **Check Frontend**
   - Open: http://localhost:5173
   - You should see the dashboard

3. **Test Scraping**
   - Go to "Auto Ingestion" page
   - Click "Start Scraping"
   - Check logs for progress

## Getting Your API Keys

### Gemini API Key (Required)
1. Go to https://makersuite.google.com/app/apikey
2. Sign in with Google account
3. Click "Create API Key"
4. Copy the key and add to backend/.env file

## Troubleshooting

### Backend won't start
- Check if port 8000 is available: `netstat -ano | findstr :8000`
- Verify .env file exists with correct values
- Check PostgreSQL is running
- Check Qdrant is running

### Frontend won't start
- Check if port 5173 is available: `netstat -ano | findstr :5173`
- Delete node_modules and run `npm install` again
- Clear npm cache: `npm cache clean --force`

### Database connection error
- Verify PostgreSQL is running
- Check DATABASE_URL in .env file
- Test connection: `psql -h localhost -U postgres -d procureai`

### CORS errors
- Ensure backend is running
- Check CORS_ORIGINS in backend/.env includes `http://localhost:5173`

## Next Steps

1. **Upload a Tender PDF**
   - Go to "Upload Tender" page
   - Upload a tender document
   - Wait for processing

2. **Use Chat Feature**
   - Go to tender detail page
   - Use the chat widget to ask questions about the tender

3. **View Bids**
   - Go to "Bids List" page
   - View submitted bids and their scores

## Development Tips

- Backend auto-reloads on file changes (--reload flag)
- Frontend hot-reloads automatically
- API docs available at http://localhost:8000/api/docs
- Check backend logs in terminal for debugging

## Stopping Services

### Docker Compose
```powershell
docker-compose down
# To also remove volumes:
docker-compose down -v
```

### Manual
- Press `Ctrl+C` in each terminal to stop services
- Stop Docker containers:
  ```powershell
  docker stop qdrant postgres
  ```

## Production Deployment

For production deployment, see [DEPLOYMENT_GUIDE.md](DEPLOYMENT_GUIDE.md)
