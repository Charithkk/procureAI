# 🚀 Manual Backend Startup Guide

## ✅ All Backends Stopped!

You can now start the backend manually.

---

## 📝 **Manual Startup Commands:**

### **In Backend Terminal:**

```powershell
# Navigate to backend folder
cd C:\Users\nanir\OneDrive\Desktop\Projects\agentathon\backend

# Activate virtual environment
.\venv\Scripts\activate

# Start backend
python -m app.main
```

---

## ✅ **What You'll See:**

```
INFO - Starting Telangana Tender Scraper application...
INFO - Scheduler started
INFO - Tender scraper scheduled to run every 6 hours
INFO - Automatic scraper scheduled successfully
INFO: Uvicorn running on http://0.0.0.0:8000
INFO: Application startup complete.
```

---

## 🌐 **After Backend Starts:**

1. **Open browser:** http://localhost:5174/tenders
2. **Click:** "🔄 Refresh Tenders"
3. **Wait:** 20-30 seconds
4. **Result:** Tenders appear!

---

## ⚠️ **CORS Issue Fixed:**

The backend is configured with CORS for port 5174:
```python
CORS_ORIGINS: "http://localhost:5173,http://localhost:5174,http://localhost:3000"
```

**After you start manually, CORS should work!**

---

## 🧪 **Quick Test After Startup:**

```powershell
# Test if backend is running
Invoke-WebRequest -Uri "http://localhost:8000/api/health" -UseBasicParsing
```

**Expected:** `{"status":"healthy","service":"Telangana Tender Scraper"}`

---

## 📊 **Full System:**

**After backend starts, you'll have:**
- ✅ Backend on port 8000
- ✅ Frontend on port 5174
- ✅ CORS properly configured
- ✅ Scheduler active
- ✅ Ready to scrape!

---

**Start the backend now using the commands above!** 🚀
