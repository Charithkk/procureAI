# ProcureAI - Complete Setup Guide

## 🎯 After pip install completes, follow these steps:

### Backend Setup

#### 1. Configure Environment Variables
```powershell
cd backend

# Copy the example file
copy .env.example .env

# Edit .env and add your GEMINI_API_KEY
notepad .env
```

**Important:** Get your Gemini API key from: https://makersuite.google.com/app/apikey

In the `.env` file, replace:
```
GEMINI_API_KEY=your_gemini_api_key_here
```
with your actual API key.

#### 2. Create PostgreSQL Database

**Option A - Using createdb (if PostgreSQL is in PATH):**
```powershell
createdb procureai
```

**Option B - Using psql:**
```powershell
psql -U postgres
# Then in psql:
CREATE DATABASE procureai;
\q
```

**Option C - Using pgAdmin:**
1. Open pgAdmin
2. Right-click "Databases"
3. Create → Database
4. Name it "procureai"
5. Click Save

#### 3. Seed the Database
```powershell
python seed_db.py
```

You should see:
```
INFO:__main__:Starting database seeding...
INFO:__main__:Seeded 5 GST registry entries
INFO:__main__:Seeded 5 company registry entries
INFO:__main__:Seeded 2 blacklist entries
INFO:__main__:Database seeding completed successfully!
```

#### 4. Start the Backend Server
```powershell
python -m app.main
```

OR use the convenience script:
```powershell
.\start.ps1
```

Backend will be available at:
- **API:** http://localhost:8000
- **Documentation:** http://localhost:8000/api/docs

---

### Frontend Setup

Open a **NEW terminal window**:

```powershell
cd frontend

# Install dependencies
npm install

# Start dev server
npm run dev
```

OR use the convenience script:
```powershell
.\start.ps1
```

Frontend will be available at: **http://localhost:5173**

---

## ✅ Verification

1. **Backend Health Check:**
   - Visit: http://localhost:8000/api/health
   - Should return: `{"status": "healthy", "service": "ProcureAI"}`

2. **Frontend:**
   - Visit: http://localhost:5173
   - Should show the ProcureAI dashboard

---

## 🚀 Quick Commands Reference

### Backend (Terminal 1)
```powershell
cd backend
.\venv\Scripts\activate
python -m app.main
```

### Frontend (Terminal 2)
```powershell
cd frontend
npm run dev
```

---

## 🐛 Troubleshooting

### Backend Issues

**"GEMINI_API_KEY not set"**
- Edit `.env` file and add your API key
- Make sure there are no quotes around the key
- Restart the server after editing

**"Database connection failed"**
- Ensure PostgreSQL is running
- Check that database `procureai` exists: `psql -l`
- Verify credentials in `.env` file

**"Module not found"**
- Make sure virtual environment is activated
- Re-run: `pip install -r requirements.txt`

### Frontend Issues

**"Cannot connect to API"**
- Ensure backend is running on port 8000
- Check browser console for errors
- Verify CORS is configured (should work by default)

**"npm install fails"**
- Try: `npm install --legacy-peer-deps`
- Or: Delete `node_modules` and `package-lock.json`, then retry

---

## 📝 Environment File Template

Your `.env` file should look like this:

```env
# Database
DATABASE_URL=postgresql://postgres:postgres@localhost:5432/procureai

# Qdrant (optional for basic testing)
QDRANT_HOST=localhost
QDRANT_PORT=6333
QDRANT_API_KEY=

# Google Gemini API - REPLACE WITH YOUR KEY
GEMINI_API_KEY=AIzaSyXXXXXXXXXXXXXXXXXXXXXXXXXXXXXX

# Application
SECRET_KEY=dev-secret-key-12345
DEBUG=True
CORS_ORIGINS=http://localhost:5173,http://localhost:3000

# File Upload
MAX_UPLOAD_SIZE=52428800
UPLOAD_DIR=./uploads

# Logging
LOG_LEVEL=INFO
```

**Update these:**
- `GEMINI_API_KEY` - Your actual API key
- `DATABASE_URL` - If your PostgreSQL username/password are different

---

## 🎯 What to Test

Once both servers are running:

1. **Upload a Tender**
   - Go to Upload page
   - Drop a PDF file (any PDF for testing)
   - AI will attempt to extract information

2. **Upload Bids**
   - Go to tender detail page
   - Upload 2-3 more PDFs as bids
   - Each will be processed

3. **Run Evaluation**
   - Click "Run AI Evaluation"
   - Wait for multi-agent processing
   - Review results

4. **View Details**
   - Click on bidders to see detailed explanations
   - Check compliance, risk, and AI reasoning

---

## 📞 Need Help?

Check these in order:

1. **Backend logs** - Look at the terminal running `python -m app.main`
2. **Browser console** - Press F12 in browser, check Console tab
3. **API docs** - Visit http://localhost:8000/api/docs to test endpoints
4. **Database** - Verify tables exist: `psql -d procureai -c "\dt"`

---

**Ready to run ProcureAI!** 🚀
