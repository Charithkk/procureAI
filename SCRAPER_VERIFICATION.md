# 🧪 Web Scraper Verification Guide

## ✅ Verification Checklist

### **Option 1: Automatic Test (Recommended)**

Run the verification script:
```powershell
cd backend
.\venv\Scripts\activate
python test_scraper.py
```

**Expected Output:**
```
==============================================================
  TELANGANA TENDER SCRAPER VERIFICATION
==============================================================

✅ ChromeDriver initialized successfully!
✅ Found 50+ tenders in X seconds!

📋 Sample tenders extracted with:
- Tender ID
- Title
- Department
- Dates
- Value
- Status

✅ SCRAPER IS WORKING!
```

---

### **Option 2: Manual Website Test**

1. **Open:** http://localhost:5174/tenders
2. **Click:** "🔄 Refresh Tenders" button
3. **Wait:** 10-20 seconds
4. **Check:**
   - ✅ Loading spinner appears
   - ✅ Success message shows
   - ✅ Tender table populates
   - ✅ Tenders have: ID, Title, Department, Dates

---

### **Option 3: API Test**

**Test the scrape endpoint directly:**
```powershell
curl -X POST http://localhost:8000/api/tenders/scrape-now
```

**Expected Response:**
```json
{
  "status": "success",
  "message": "Scraping completed",
  "stats": {
    "found": 50,
    "added": 50,
    "updated": 0,
    "closed": 0
  },
  "duration_seconds": 15
}
```

---

## 🔍 Troubleshooting

### **Error: ChromeDriver not working**

**Solution:**
```powershell
pip install webdriver-manager --upgrade
```

Or download manually:
1. Check Chrome version: chrome://version/
2. Download matching ChromeDriver: https://chromedriver.chromium.org/
3. Add to PATH or place in backend folder

---

### **Error: No tenders found**

**Possible Causes:**
1. **Portal structure changed**
   - Solution: Update selectors in `telangana_scraper.py`

2. **Network/timeout issues**
   - Solution: Increase `time.sleep()` in scraper

3. **Table ID changed**
   - Solution: Inspect https://tender.telangana.gov.in/ and update table selector

---

### **Error: CORS blocked**

**Solution:** Already fixed in `config.py` - restart backend if needed

---

## ✅ Success Indicators

**Scraper is working if:**
- ✅ test_scraper.py shows "SCRAPER IS WORKING!"
- ✅ Manual scrape returns tender data
- ✅ Database has tenders: `SELECT COUNT(*) FROM tenders;`
- ✅ Website displays tenders in table
- ✅ Chatbot can search tenders

---

## 📊 Check Database

**Verify tenders in database:**
```sql
-- Connect to PostgreSQL
psql -U postgres -d procureai

-- Count tenders
SELECT COUNT(*) FROM tenders;

-- View sample tenders
SELECT tender_id, title, department, status 
FROM tenders 
LIMIT 5;

-- Check scraper logs
SELECT * FROM scraper_logs 
ORDER BY scrape_time DESC 
LIMIT 5;
```

---

## 🎯 Quick Verification (30 seconds)

1. **Backend running?**
   ```
   http://localhost:8000/api/health
   Should return: {"status":"healthy"}
   ```

2. **Frontend running?**
   ```
   http://localhost:5174
   Should show dashboard
   ```

3. **Scraper working?**
   ```
   Click "Refresh Tenders" on /tenders page
   Wait 15 seconds
   Should show tenders or error message
   ```

4. **Database has data?**
   ```
   http://localhost:8000/api/tenders/stats/summary
   Should return: {"total_tenders": >0}
   ```

---

## 🚨 Common Issues

| Issue | Solution |
|-------|----------|
| ChromeDriver error | `pip install webdriver-manager` |
| No tenders scraped | Check selectors in scraper.py |
| CORS error | Restart backend |
| Database empty | Run manual scrape |
| Scraper timeout | Increase sleep time in scraper |

---

## ✅ Final Verification

**All systems working if:**
1. ✅ test_scraper.py passes
2. ✅ Manual scrape succeeds
3. ✅ Tenders appear on website
4. ✅ Chatbot can search tenders
5. ✅ Database has data

---

**For detailed logs, check:**
- Backend terminal output
- Browser console (F12)
- Database scraper_logs table
