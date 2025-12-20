# ✅ System Verification Checklist

## 📋 **Complete Feature Verification**

---

## ✅ **Feature 1: Display Current Tenders from Telangana Portal**

### **What Should Happen:**
- Tenders from https://tender.telangana.gov.in/ appear on your website
- Table shows: Tender ID, Title, Department, Published Date, Closing Date, Status

### **Test Steps:**
1. ✅ Open: http://localhost:5174/tenders
2. ✅ Check if tenders are displayed in table
3. ✅ Verify tender data matches Telangana portal

### **Expected Result:**
- ✅ Tender table populated with data
- ✅ Each tender has: ID, Title, Department, Dates

### **Status:** ⬜ PASS / ⬜ FAIL

**If FAIL:**
- Check backend terminal for errors
- Verify scraper ran: Check scraper_logs table
- Test manual scrape button

---

## ✅ **Feature 2: Automatic 6-Hour Timer**

### **What Should Happen:**
- System automatically scrapes every 6 hours
- No manual intervention needed
- Schedule starts when backend launches

### **Test Steps:**
1. ✅ Check backend terminal for: "Tender scraper scheduled to run every 6 hours"
2. ✅ Verify scheduler is active: Look for APScheduler logs
3. ✅ Check database scraper_logs table for automatic runs

### **Expected Result:**
```
INFO - Scheduler started
INFO - Added job "Telangana Tender Scraper" to job store "default"
INFO - Tender scraper scheduled to run every 6 hours
```

### **Status:** ⬜ PASS / ⬜ FAIL

**Verification Command:**
```sql
-- Check scraper logs
SELECT scrape_time, status, tenders_found, tenders_added 
FROM scraper_logs 
ORDER BY scrape_time DESC 
LIMIT 5;
```

---

## ✅ **Feature 3: Manual "Refresh Tenders" Button**

### **What Should Happen:**
- Button on /tenders page
- Click → Trigger immediate scrape
- Show loading spinner
- Display results in alert/message

### **Test Steps:**
1. ✅ Go to: http://localhost:5174/tenders
2. ✅ Look for "🔄 Refresh Tenders" button (top-right)
3. ✅ Click the button
4. ✅ Wait for scraping (15-30 seconds)
5. ✅ Check for success/error message

### **Expected Result:**
- ✅ Button exists and is clickable
- ✅ Loading spinner appears
- ✅ After scraping: Success message shows
- ✅ Message includes tender count

### **Status:** ⬜ PASS / ⬜ FAIL

---

## ✅ **Feature 4: "No Tenders Found" Alert**

### **What Should Happen:**
- If scraping finds 0 new tenders → Show alert
- Message: "No new tenders found"

### **Test Steps:**
1. ✅ Click "Refresh Tenders" multiple times
2. ✅ Second click should find 0 new (all already added)
3. ✅ Check for appropriate message

### **Expected Result:**
- ✅ Message shows tender stats
- ✅ Shows: Found: X, Added: 0, Updated: Y

### **Status:** ⬜ PASS / ⬜ FAIL

---

## ✅ **Feature 5: "X Tenders Found" Success Message**

### **What Should Happen:**
- After successful scrape → Show success message
- Message includes: "Found X tenders, Added Y"

### **Test Steps:**
1. ✅ Clear database (optional - for fresh test)
2. ✅ Click "Refresh Tenders"
3. ✅ Check success message

### **Expected Result:**
```
✅ Scraping completed successfully!
Found: 50 | Added: 50 | Updated: 0 | Closed: 0
```

### **Status:** ⬜ PASS / ⬜ FAIL

---

## ✅ **Feature 6: Tender List Auto-Updates**

### **What Should Happen:**
- After scraping → Tender table refreshes automatically
- New tenders appear without manual page reload

### **Test Steps:**
1. ✅ Note current tender count
2. ✅ Click "Refresh Tenders"
3. ✅ Wait for completion
4. ✅ Check if new tenders appear in table

### **Expected Result:**
- ✅ Table updates automatically
- ✅ New tenders visible
- ✅ No page refresh needed

### **Status:** ⬜ PASS / ⬜ FAIL

---

## 🔍 **Technical Verification**

### **Backend Health Check:**
```powershell
# Test API
Invoke-WebRequest -Uri "http://localhost:8000/api/health"
```
**Expected:** `{"status":"healthy"}`

### **Database Check:**
```sql
-- Connect to database
psql -U postgres -d procureai

-- Count tenders
SELECT COUNT(*) FROM tenders;

-- Check for duplicates
SELECT tender_id, COUNT(*) 
FROM tenders 
GROUP BY tender_id 
HAVING COUNT(*) > 1;

-- View sample tenders
SELECT tender_id, title, department, status 
FROM tenders 
LIMIT 5;
```

### **Scheduler Check:**
```powershell
# In backend terminal, look for:
# "Scheduler started"
# "Added job 'Telangana Tender Scraper'"
```

---

## 🐛 **Common Issues & Fixes**

### ❌ **Issue 1: No Tenders Displayed**

**Symptoms:**
- Empty table on /tenders page
- "0 tenders" message

**Diagnosis:**
```sql
SELECT COUNT(*) FROM tenders;
```

**Fixes:**
1. Run manual scrape: Click "Refresh Tenders"
2. Check backend terminal for errors
3. Verify ChromeDriver installed: `pip list | grep webdriver`
4. Test scraper: `python test_scraper.py`

---

### ❌ **Issue 2: CORS Errors**

**Symptoms:**
```
Access to XMLHttpRequest blocked by CORS policy
```

**Fix:**
1. Check `app/config.py` has port 5174
2. Restart backend
3. Clear browser cache

---

### ❌ **Issue 3: Scraper Timeout**

**Symptoms:**
- Scraping takes too long
- Times out before completion

**Fix:**
1. Increase timeout in `telangana_scraper.py`:
   ```python
   time.sleep(10)  # Increase from 5 to 10
   WebDriverWait(self.driver, 30)  # Increase from 20 to 30
   ```

---

### ❌ **Issue 4: Duplicate Tenders**

**Symptoms:**
- Same tender appears multiple times

**Diagnosis:**
```sql
SELECT tender_id, COUNT(*) 
FROM tenders 
GROUP BY tender_id 
HAVING COUNT(*) > 1;
```

**Fix:**
- Scraper has INSERT/UPDATE logic
- Should not create duplicates
- If found, run: `python reset_db.py` and re-scrape

---

### ❌ **Issue 5: Scheduler Not Running**

**Symptoms:**
- No automatic scraping after 6 hours
- No scheduler logs in terminal

**Diagnosis:**
```
# Look for in backend terminal:
grep -i "scheduler" backend.log
```

**Fix:**
1. Check `app/main.py` startup event
2. Restart backend
3. Verify APScheduler installed: `pip list | grep APScheduler`

---

## ✅ **Final System Check**

### **All Features Working:**
- ✅ Tenders display from Telangana portal
- ✅ 6-hour automatic timer active
- ✅ Manual refresh button works
- ✅ Success messages show tender count
- ✅ Error messages show when no new tenders
- ✅ Table auto-updates after scraping

### **Backend Status:**
- ✅ Server running on port 8000
- ✅ Database connected
- ✅ Scheduler active
- ✅ CORS configured

### **Frontend Status:**
- ✅ Server running on port 5174
- ✅ Tender page loads
- ✅ Refresh button visible
- ✅ Chatbot icon present

---

## 📊 **Performance Metrics**

| Metric | Expected | Actual | Status |
|--------|----------|--------|--------|
| Scraping Time | < 30 sec | __ sec | ⬜ |
| Tenders Found | > 0 | __ | ⬜ |
| Data Quality | > 80% | __% | ⬜ |
| API Response | < 2 sec | __ sec | ⬜ |
| Page Load | < 3 sec | __ sec | ⬜ |

---

## 🎯 **Testing Procedure**

### **Step 1: Fresh Start Test**
```powershell
# Stop all
# Clear database: python reset_db.py
# Start backend
# Start frontend
# Test manual scrape
```

### **Step 2: Verify Results**
- Check tender count
- Verify data quality
- Test filters (All/Open/Closed)
- Test tender detail pages

### **Step 3: Test Automatic Updates**
- Wait 6 hours (or modify scheduler to 5 minutes for testing)
- Check scraper_logs for new entry
- Verify tenders updated

---

## 📝 **Test Results Log**

**Date:** _____________
**Tester:** _____________

| Test | Result | Notes |
|------|--------|-------|
| Tenders Display | ⬜ PASS / ⬜ FAIL | |
| 6-Hour Timer | ⬜ PASS / ⬜ FAIL | |
| Manual Button | ⬜ PASS / ⬜ FAIL | |
| Success Message | ⬜ PASS / ⬜ FAIL | |
| Error Message | ⬜ PASS / ⬜ FAIL | |
| Auto-Update | ⬜ PASS / ⬜ FAIL | |

**Overall Status:** ⬜ ALL PASS / ⬜ SOME FAIL

---

## 🚀 **Quick Test Commands**

```powershell
# Test scraper manually
Invoke-WebRequest -Uri "http://localhost:8000/api/tenders/scrape-now" -Method POST -UseBasicParsing

# Check tender count
Invoke-WebRequest -Uri "http://localhost:8000/api/tenders/stats/summary" -UseBasicParsing

# View scraper logs
Invoke-WebRequest -Uri "http://localhost:8000/api/tenders/scraper/logs" -UseBasicParsing
```

---

**Use this checklist to systematically verify all features!**
