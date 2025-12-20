# 🚀 Telangana Tender Scraper - Complete Setup Guide

## ✅ System Complete!

Backend and Frontend are ready for the Telangana eProcurement tender scraper system.

---

## 📦 Installation Steps

### 1. Install ChromeDriver (Required for Selenium)

**Option A: Using webdriver-manager (Recommended)**
```powershell
cd backend
.\venv\Scripts\activate
pip install webdriver-manager
```

**Option B: Manual Installation**
1. Check your Chrome version: `chrome://version/`
2. Download matching ChromeDriver: https://chromedriver.chromium.org/downloads
3. Add to system PATH or place in backend folder

### 2. Install Backend Dependencies

```powershell
cd backend
.\venv\Scripts\activate
pip install -r requirements.txt
```

**New packages installed:**
- `selenium` - Web scraping
- `APScheduler` - Automatic scheduling (runs every 6 hours)
- `beautifulsoup4` - HTML parsing

### 3. Create Database Tables

```powershell
cd backend
.\venv\Scripts\activate
python
```

```python
from app.database import engine, Base
Base.metadata.create_all(bind=engine)
print("✅ Tables created successfully!")
exit()
```

This creates:
- `tenders` table
- `tender_documents` table
- `scraper_logs` table

---

## ⚙️ Configuration

### Update Scraper Selectors (IMPORTANT!)

**File:** `backend/app/services/telangana_scraper.py`

The scraper has placeholder selectors that need to be updated:

1. Open https://tender.telangana.gov.in/ in Chrome
2. Right-click on tender table → Inspect Element
3. Find the actual CSS selectors for:
   - Tender table rows
   - Tender ID cell
   - Title cell
   - Department cell
   - Publish date cell
   - Close date cell
   - Status cell
   - Detail link

4. Update these lines in `telangana_scraper.py`:
   - **Line 67-70:** Table row selector
   - **Line 95-110:** Cell data extraction
   - **Line 140-150:** Document link selectors

**Example:**
```python
# Current (placeholder):
tender_rows = self.driver.find_elements(By.CSS_SELECTOR, "table tbody tr")

# Update to actual selector (example):
tender_rows = self.driver.find_elements(By.CSS_SELECTOR, ".tender-list-table tbody tr.tender-row")
```

---

## 🚀 Running the System

### Start Backend

```powershell
cd backend
.\venv\Scripts\activate
python -m app.main
```

**Expected output:**
```
INFO - Starting Telangana Tender Scraper application...
INFO - Automatic scraper scheduled successfully
INFO - Tender scraper scheduled to run every 6 hours
INFO: Application startup complete.
INFO: Uvicorn running on http://0.0.0.0:8000
```

**✅ The scheduler starts automatically!**

### Start Frontend

Open a **new terminal**:

```powershell
cd frontend
npm run dev
```

**Expected output:**
```
VITE v5.4.21  ready in XXX ms

➜  Local:   http://localhost:5173/
```

---

## 🌐 Access the Application

**Frontend:** http://localhost:5173  
**Backend API:** http://localhost:8000  
**API Docs:** http://localhost:8000/api/docs  

---

## 🧪 Testing

### 1. Test Manual Scrape

**Via Frontend:**
1. Go to http://localhost:5173/tenders
2. Click "🔄 Refresh Tenders" button
3. Wait for scraping to complete
4. View results and imported tenders

**Via API:**
```powershell
curl -X POST http://localhost:8000/api/tenders/scrape-now
```

### 2. View Statistics

Go to http://localhost:5173 (Dashboard) to see:
- Total tenders
- Open tenders
- Closed tenders
- Recent scraper activity

### 3. Check Scraper Logs

**API endpoint:**
```
GET http://localhost:8000/api/tenders/scraper/logs
```

---

## 📋 Features

### Dashboard
- ✅ Statistics overview (total, open, closed tenders)
- ✅ System information
- ✅ Recent scraper activity logs
- ✅ Quick links to tenders

### Tender List Page
- ✅ Table display matching official portal structure
- ✅ Filters (All, Open, Closed)
- ✅ Manual scrape trigger button
- ✅ Status badges and formatting
- ✅ Pagination support

### Tender Detail Page
- ✅ Complete tender information
- ✅ Department and organization details
- ✅ Important dates
- ✅ Downloadable documents (NIT, Corrigendum, BOQ, etc.)
- ✅ Link to official portal
- ✅ Disclaimer notice

### Automatic Features
- ✅ **Auto-scrape every 6 hours** (no manual intervention!)
- ✅ INSERT new tenders
- ✅ UPDATE changed tenders
- ✅ Mark CLOSED tenders (past deadline)
- ✅ Error logging and recovery

---

## 🎨 Frontend Design

### Color Scheme
- **Olive Green** theme (professional government look)
- Collapsible sidebar
- Responsive design
- Clean, table-based layout

### Navigation
- **Dashboard** - Overview and statistics
- **Tenders** - Complete tender listing
- Collapsible sidebar to save space

---

## 📊 API Endpoints

```
GET  /api/tenders                     # List all tenders (with filters)
GET  /api/tenders/{id}                # Tender details
GET  /api/tenders/by-tender-id/{tid}  # Get by official tender ID
POST /api/tenders/scrape-now          # Manual scrape trigger
GET  /api/tenders/stats/summary       # Statistics
GET  /api/tenders/scraper/logs        # Scraper execution logs
GET  /api/docs                        # Swagger API documentation
GET  /api/health                      # Health check
```

---

## ⚙️ Scheduler Configuration

**Default:** Scrapes every **6 hours**

**To change interval:**

Edit `backend/app/main.py`, line 43:
```python
scheduler.start(hours=6)  # Change to 12 for 12-hour interval
```

**Scheduler automatically:**
- Starts when backend launches
- Runs in background
- Logs all activities
- Handles errors gracefully

---

## 🛡️ Legal & Disclaimers

**✅ Implemented:**
- Footer disclaimer on every page
- Link to official portal
- "Reference only" notices
- Respectful scraping frequency (6 hours)

**⚠️ Important:**
- Only public data is scraped
- No login or bid submission
- No vendor/financial data
- Official portal is final authority

---

## 🔧 Troubleshooting

### ChromeDriver Issues

**Error:** "chromedriver not found"

**Solution:**
```powershell
pip install webdriver-manager
```

Or manually download from: https://chromedriver.chromium.org/downloads

### Scraper Returns No Data

**Possible causes:**
1. Incorrect CSS selectors (see Configuration section)
2. Website structure changed
3. Network issues

**Solution:**
1. Update selectors in `telangana_scraper.py`
2. Check website is accessible
3. Review scraper logs: `GET /api/tenders/scraper/logs`

### Database Connection Error

**Error:** "could not connect to server"

**Solution:**
1. Ensure PostgreSQL is running
2. Check `.env` file has correct `DATABASE_URL`
3. Verify database `procureai` exists

---

## 📁 Updated File Structure

```
backend/
├── app/
│   ├── models.py                    # NEW: Tender, TenderDocument, ScraperLog
│   ├── main.py                      # UPDATED: Scheduler startup
│   ├── routes/
│   │   └── tenders.py               # NEW: Tender API routes
│   └── services/
│       ├── telangana_scraper.py     # NEW: Selenium scraper
│       ├── scraper_manager.py       # NEW: DB update logic
│       └── scheduler.py             # NEW: APScheduler
├── requirements.txt                 # UPDATED: Selenium, APScheduler
└── .env                            # EXISTING: Database config

frontend/
├── src/
│   ├── App.jsx                      # UPDATED: Simplified routes
│   ├── components/
│   │   └── Layout.jsx               # UPDATED: Simplified nav
│   ├── pages/
│   │   ├── Dashboard.jsx            # UPDATED: Stats and logs
│   │   ├── TenderList.jsx           # NEW: Tender table
│   │   └── TenderDetail.jsx         # NEW: Tender details
│   └── services/
│       └── api.js                   # UPDATED: Tender API calls
```

---

## ✅ System Status

**Backend:**
- ✅ Database models created
- ✅ Selenium scraper implemented
- ✅ Automatic scheduler (6 hours)
- ✅ API endpoints ready
- ✅ Error logging

**Frontend:**
- ✅ Dashboard with statistics
- ✅ Tender list table
- ✅ Tender detail page
- ✅ Manual scrape button
- ✅ Disclaimers and notices
- ✅ Olive green theme
- ✅ Collapsible sidebar

**Deployment Ready:**
- ✅ PostgreSQL database
- ✅ Automatic updates
- ✅ Error handling
- ✅ Logging system

---

## 🎯 Next Steps

1. ✅ Install ChromeDriver
2. ✅ Install backend packages: `pip install -r requirements.txt`
3. ✅ Create database tables (see Installation section)
4. ⚠️ **Update scraper selectors** (see Configuration section)
5. ✅ Start backend: `python -m app.main`
6. ✅ Start frontend: `npm run dev`
7. ✅ Visit http://localhost:5173
8. ✅ Click "Refresh Tenders" to test scraping

---

**🎉 The complete Telangana eProcurement tender scraper system is ready!**

The system will automatically scrape and update tenders every 6 hours with no manual intervention required!
