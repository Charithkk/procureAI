# 🚀 Agentathon Tender Automation - Demo Guide

This guide explains how to run and demonstrate the **Tender Scraping & AI Compliance Agent** we have built.

## 🏗️ 1. Architecture Overview
- **Scraper:** Automatically fetches tenders from Telangana eProcurement.
- **RAG System:** Stores tender data and documents for analysis.
- **AI Agent:** A "Compliance Officer" Bot that:
  - 📥 **Reads** the tender PDF (OCR).
  - ⚖️ **Compares** it against `POLICY_RULES.md`.
  - 🚦 **Decides:** ACCEPT / REJECT.

---

## 🏃 2. How to Run

### **Backend** (running on port 8000)
```bash
cd backend
venv\Scripts\activate
python -m app.main
```
*(Currently running in your terminal)*

### **Frontend** (running on port 5174)
```bash
cd frontend
npm run dev
```
*(Currently running in your terminal)*

---

## 🎮 3. Demo Flow (Try this!)

### **Step 1: View Scraped Tenders**
1. Open **[http://localhost:5174](http://localhost:5174)**.
2. You will see a list of live tenders (e.g., "MDO for Naini Coal Mine").

### **Step 2: AI Compliance Check**
1. Click on any **Tender** to open the Detail View.
2. Look for the **"🤖 AI Policy Screening"** section at the top.
3. If it says "NEEDS SCREENING", click **"Run Compliance Check"**.
   - 📉 Watch the animation: "Fetching Policies... Analyzing PDF...".
   - ✨ See the Result:
     - **Status:** `REJECT` or `ACCEPT`.
     - **Reason:** e.g., *"Rejected because Location is Odisha (Violation of Policy #3)".*
     - **Risk Score:** `90/100`.

### **Step 3: Verify "Proper OCR"**
- The AI's reasoning often cites details **buried in the PDF** (like "Coal Mining" or specific technical terms), proving it read the document.

### **Step 4: Check the "Brain"**
- Open `POLICY_RULES.md` in the root folder.
- You can edit this file (e.g., change "Max Value" to ₹10 Crores) to change how the AI behaves!

---

## ✅ Current Status
- **Scraper:** ✅ Working (Navigation fixes applied).
- **Database:** ✅ PostgreSQL active.
- **AI Model:** ✅ `gemini-flash-latest` (Fixed Quota/404 issues).
- **OCR:** ✅ `PyMuPDF` implementation active.
- **UI:** ✅ Fully interactive.

**Ready for presentation!** 🚀
