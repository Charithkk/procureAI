# Telangana eProcurement Tender Scraper System

## 📋 System Overview

Automated tender scraping and display system for the Telangana eProcurement portal (https://tender.telangana.gov.in/).

**Purpose:** Automatically fetch and display public tender information without login or bid submission capabilities.

---

## ✅ What's Been Built

### Backend Components:

1. **Database Models** (`app/models.py`)
   - `Tender` - Stores tender information
   - `TenderDocument` - Stores tender documents (NIT, corrigenda, etc.)
   - `ScraperLog` - Tracks scraper execution history

2. **Selenium Scraper** (`app/services/telangana_scraper.py`)
   - Scrapes tender list from portal
   - Extracts tender details and documents
   - Headless Chrome browser
   - Date parsing and document classification

3. **Scraper Manager** (`app/services/scraper_manager.py`)
   - INSERT new tenders
   - UPDATE changed tenders
   - Mark CLOSED tenders (past closing date)
   - Database synchronization logic

4. **Scheduler** (`app/services/scheduler.py`)
   - APScheduler - runs automatically every **6 hours**
   - No manual setup needed!
   - Starts automatically with the backend

5. **API Routes** (`app/routes/tenders.py`)
   - `GET /api/tenders` - List all tenders
   - `GET /api/tenders/{id}` - Tender details
   - `POST /api/tenders/scrape-now` - Manual scrape trigger
   - `GET /api/tenders/stats/summary` - Statistics
   - `GET /api/tenders/scraper/logs` - Scraper logs

---

## 🔧 What You Need to Provide

### 1. Install ChromeDriver

The scraper uses Selenium with Chrome. You need to install ChromeDriver:

**Option A: Automatic (Recommended)**
```powershell
# Install using pip
pip install webdriver-manager
```

**Option B: Manual**
1. Download ChromeDriver: https://chromedriver.chromium.org/downloads
2. Match your Chrome browser version
3. Add to system PATH or place in project folder

### 2. Install Python Packages

```powershell
cd backend
.\venv\Scripts\activate
pip install -r requirements.txt
```

**Key new packages:**
- `selenium` - Web scraping
- `APScheduler` - Automatic scheduling
- `beautifulsoup4` - HTML parsing

### 3. Update .env (if needed)

The existing `.env` should work. Just ensure:
```env
DATABASE_URL=postgresql://postgres:your_password@localhost:5432/procureai
CORS_ORIGINS=http://localhost:5173,http://localhost:3000
DEBUG=True
LOG_LEVEL=INFO
```

---

## ⚙️ How It Works

### Automatic Scraping Flow:

1. **Scheduler starts** when backend launches
2. **Every 6 hours**, scraper runs automatically:
   ```
   Open https://tender.telangana.gov.in/
   ↓
   Extract tender list
   ↓
   For each tender:
   - Check if exists in DB
   - If new → INSERT
   - If changed → UPDATE
   - Get documents from detail page
   ↓
   Mark closed tenders (past closing date)
   ↓
   Log results to database
   ```

3. **No manual intervention needed!**

### Manual Scraping:

You can also trigger scraping manually:
- Via API: `POST http://localhost:8000/api/tenders/scrape-now`
- Via frontend: "Refresh Tenders" button

---

## 📊 Database Schema

```sql
-- Tenders table
CREATE TABLE tenders (
    id VARCHAR(36) PRIMARY KEY,
    tender_id VARCHAR(100) UNIQUE NOT NULL,  -- Official tender ID
    title TEXT NOT NULL,
    department VARCHAR(500),
    organization VARCHAR(500),
    publish_date TIMESTAMP,
    close_date TIMESTAMP,
    status VARCHAR(50) DEFAULT 'OPEN',
    detail_url TEXT,
    tender_value VARCHAR(100),
    location VARCHAR(200),
    created_at TIMESTAMP DEFAULT NOW(),
    last_updated TIMESTAMP DEFAULT NOW(),
    last_scraped TIMESTAMP DEFAULT NOW()
);

-- Tender documents table
CREATE TABLE tender_documents (
    id VARCHAR(36) PRIMARY KEY,
    tender_id VARCHAR(36) REFERENCES tenders(id) ON DELETE CASCADE,
    document_name VARCHAR(500) NOT NULL,
    document_url TEXT NOT NULL,
    document_type VARCHAR(100),  -- NIT, Corrigendum, Amendment, BOQ
    file_size VARCHAR(50),
    created_at TIMESTAMP DEFAULT NOW()
);

-- Scraper logs table
CREATE TABLE scraper_logs (
    id SERIAL PRIMARY KEY,
    scrape_time TIMESTAMP DEFAULT NOW(),
    status VARCHAR(50),  -- SUCCESS, FAILED, PARTIAL
    tenders_found INTEGER DEFAULT 0,
    tenders_added INTEGER DEFAULT 0,
    tenders_updated INTEGER DEFAULT 0,
    tenders_closed INTEGER DEFAULT 0,
    error_message TEXT,
    duration_seconds INTEGER
);
```

---

## 🚀 How to Run

### 1. Setup Database

```powershell
# Database should already exist (procureai)
# Just need to create new tables

cd backend
.\venv\Scripts\activate
python
```

```python
from app.database import engine, Base
Base.metadata.create_all(bind=engine)
exit()
```

### 2. Start Backend

```powershell
cd backend
.\venv\Scripts\activate
python -m app.main
```

**The scheduler will start automatically!**

You'll see:
```
INFO - Starting Telangana Tender Scraper application...
INFO - Automatic scraper scheduled successfully
INFO - Tender scraper scheduled to run every 6 hours
```

### 3. Test Manual Scrape

```powershell
# In a new terminal or use Postman
curl -X POST http://localhost:8000/api/tenders/scrape-now
```

---

## 📡 API Endpoints

```
GET  /api/tenders                    # List all tenders
GET  /api/tenders/{id}               # Tender details
GET  /api/tenders/by-tender-id/{tid} # Get by official tender ID
POST /api/tenders/scrape-now         # Manual scrape trigger
GET  /api/tenders/stats/summary      # Statistics
GET  /api/tenders/scraper/logs       # Scraper execution logs

GET  /api/docs                       # API documentation (Swagger)
GET  /api/health                     # Health check
```

---

## ⚠️ Important Notes

### Scraper Customization Required

The scraper contains **placeholder selectors** that need to be updated based on the actual Telangana portal structure:

**File:** `app/services/telangana_scraper.py`

**Lines to update:**
- Line 67-70: CSS selectors for tender table rows
- Line 95-110: Cell indices for extracting tender data
- Line 140-150: Document link selectors

**How to find correct selectors:**
1. Open https://tender.telangana.gov.in/ in Chrome
2. Right-click on tender table → Inspect
3. Find the actual CSS selectors
4. Update the scraper code

### Scheduler Configuration

**Default:** Runs every 6 hours

**To change interval:**
Edit `app/main.py`, line 43:
```python
scheduler.start(hours=6)  # Change to hours=12 for 12-hour interval
```

---

## 🔍 Monitoring

### Check if scraper is running:
```
GET http://localhost:8000/api/tenders/scraper/logs
```

### View statistics:
```
GET http://localhost:8000/api/tenders/stats/summary
```

---

## 🛡️ Legal & Safety

**Disclaimer:** All scraped data is from public pages only. No login, no bid data, no vendor information.

**Scraping frequency:** 6 hours is respectful to the server.

**Frontend disclaimer:** "Tender information is sourced from the Telangana eProcurement portal and is for reference only. The official portal is the final authority."

---

## ✅ Next Steps

1. Install ChromeDriver
2. Install Python packages: `pip install -r requirements.txt`
3. Create database tables (see "How to Run" section)
4. Update scraper selectors (see "Scraper Customization" section)
5. Start backend
6. Test manual scrape
7. Build frontend (coming next)

---

**The backend is ready! The scheduler will automatically scrape tenders every 6 hours.** 🎉

Now I'll build the frontend to display the tenders...
