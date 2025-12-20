# Quick Start Guide for ProcureAI

## Prerequisites Check

Before starting, ensure you have:
- [ ] Python 3.11 or higher installed
- [ ] Node.js 18 or higher installed
- [ ] PostgreSQL 14 or higher installed and running
- [ ] Google Gemini API key (get from https://makersuite.google.com/app/apikey)

## Step-by-Step Setup

### 1. Backend Setup

```powershell
# Navigate to backend
cd backend

# Create virtual environment
python -m venv venv

# Activate virtual environment (Windows)
.\venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Copy environment template
copy .env.example .env

# Edit .env file and add your GEMINI_API_KEY
# You can use notepad or any text editor
notepad .env
```

#### Configure .env file:
- Set `GEMINI_API_KEY` to your actual API key
- Update `DATABASE_URL` if your PostgreSQL credentials are different
- Keep other settings as default for development

```powershell
# Create PostgreSQL database
# Open psql or PostgreSQL client and run:
# CREATE DATABASE procureai;

# OR use command line:
createdb procureai

# Seed mock registry data
python seed_db.py

# Start backend server
python -m app.main
```

Backend will be running at: **http://localhost:8000**  
API documentation: **http://localhost:8000/api/docs**

### 2. Frontend Setup

Open a **new terminal window**:

```powershell
# Navigate to frontend
cd frontend

# Install dependencies
npm install

# Start development server
npm run dev
```

Frontend will be running at: **http://localhost:5173**

### 3. Access the Application

Open your browser and go to: **http://localhost:5173**

## Testing the System

### Upload a Test Tender

1. Go to **Upload** page
2. Create a sample tender PDF or use any existing PDF
3. Upload it with a tender name like "Road Construction Tender 2025"
4. The AI will extract information

### Upload Test Bids

1. Go to the tender detail page
2. Upload bid PDFs from vendors
3. Try uploading at least 2-3 bids

### Run Evaluation

1. Click **"Run AI Evaluation"** button
2. Wait for the multi-agent evaluation to complete
3. Review the compliance, risk, and fraud detection results
4. Click on bidders to see detailed AI explanations

### Download Report

1. Click **"Download Report"** to get audit-ready HTML report
2. Review the transparent explanations

## Troubleshooting

### Backend Issues

**Error: "GEMINI_API_KEY not set"**
- Make sure you've created `.env` file from `.env.example`
- Add your actual Gemini API key

**Error: "Database connection failed"**
- Ensure PostgreSQL is running
- Check that database `procureai` exists
- Verify credentials in `.env`

**Error: "Module not found"**
- Make sure virtual environment is activated
- Run `pip install -r requirements.txt` again

### Frontend Issues

**Error: "Cannot connect to backend"**
- Ensure backend is running on port 8000
- Check browser console for CORS errors

**Blank page or errors**
- Check browser console for JavaScript errors
- Try clearing cache and reloading
- Ensure all npm packages installed: `npm install`

## Quick Commands Reference

### Backend
```powershell
# Activate venv
cd backend
.\venv\Scripts\activate

# Run server
python -m app.main

# Seed database
python seed_db.py
```

### Frontend
```powershell
# Install packages
cd frontend
npm install

# Run dev server
npm run dev

# Build for production
npm run build
```

## What to Test

✅ **Upload Tender** - Test PDF extraction  
✅ **Upload Bids** - Test bidder data extraction  
✅ **Run Evaluation** - Test multi-agent orchestration  
✅ **View Compliance** - Check rule-based evaluation  
✅ **View Risk Assessment** - Check fraud detection  
✅ **Read Explanations** - Check AI-generated transparency  
✅ **Download Report** - Check audit-ready output  

## Demo Flow

1. **Upload a tender PDF** → AI extracts requirements
2. **Upload 3-4 bid PDFs** → AI extracts bidder data
3. **Run Evaluation** → Multi-agent analysis
4. **Review Results** → See qualified/not qualified status
5. **Check Risk Flags** → View fraud indicators
6. **Read AI Explanations** → Understand decisions
7. **Download Report** → Get audit documentation

## Next Steps

- Explore the API documentation at `/api/docs`
- Check the implementation plan in `IMPLEMENTATION_PLAN.md`
- Read the full README.md for detailed architecture

---

**Happy Testing! 🚀**

If you encounter any issues, check the console logs (both backend terminal and browser console) for detailed error messages.
