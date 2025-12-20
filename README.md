# ProcureAI 🤖

**AI-Powered Transparent Tender Evaluation System for Government Procurement**

ProcureAI is a comprehensive web application that uses Google Gemini 3 AI to automate and enhance the tender evaluation process for government procurement teams. It provides fraud detection, compliance checking, risk assessment, and audit-ready explanations.

---

## 🎯 Problem Statement

Government procurement teams face challenges:

- **Document-heavy**: Hundreds of pages of tender conditions and bid PDFs
- **Rule-intensive**: Complex GFR, CVC guidelines, department SOPs, and tender-specific clauses
- **Vulnerable to fraud**: Human error, bias, collusive bidding, and repeat offenders not being flagged

## 💡 Solution

ProcureAI provides:

✅ **Automated extraction** of structured data from PDF documents  
✅ **Compliance evaluation** against government rules and tender clauses  
✅ **Fraud detection** including collusion and duplicate entity detection  
✅ **Risk scoring** with AI-generated explanations  
✅ **Transparent, audit-ready reports** defendable to RTI and vigilance bodies  

---

## 🏗️ Architecture

### Multi-Agent System

1. **Ingestion & Extraction Agent** - Converts PDFs to structured data using Gemini 3
2. **Compliance Evaluation Agent** - Validates legal, financial, and technical requirements
3. **External Verification Agent** - Checks GST, company registry, and blacklists
4. **Fraud & Risk Agent** - Detects collusion, calculates risk scores
5. **Explainability & Report Agent** - Generates transparent, audit-ready explanations
6. **Orchestrator** - Coordinates all agents sequentially

### Tech Stack

**Backend:**
- Python 3.11+ with FastAPI
- PostgreSQL (tender data, bidders, evaluations)
- Qdrant (vector search for policy/clause retrieval)
- Google Gemini 3 (AI extraction and reasoning)
- PyMuPDF / pdfplumber (PDF processing)

**Frontend:**
- React 18 + Vite
- Tailwind CSS (premium design system)
- Recharts (data visualization)
- Axios (API communication)

---

## 🚀 Getting Started

### Prerequisites

- Python 3.11+
- Node.js 18+
- PostgreSQL 14+
- Google Gemini API Key

### Backend Setup

1. **Navigate to backend directory:**
   ```bash
   cd backend
   ```

2. **Create virtual environment:**
   ```bash
   python -m venv venv
   venv\Scripts\activate  # On Windows
   # source venv/bin/activate  # On Linux/Mac
   ```

3. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

4. **Configure environment:**
   ```bash
   cp .env.example .env
   ```
   
   Edit `.env` and add:
   - `GEMINI_API_KEY` - Your Google Gemini API key
   - `DATABASE_URL` - PostgreSQL connection string
   - Other settings as needed

5. **Create database:**
   ```bash
   # Create PostgreSQL database named 'procureai'
   createdb procureai
   ```

6. **Seed mock registry data:**
   ```bash
   python seed_db.py
   ```

7. **Run the server:**
   ```bash
   python -m app.main
   # OR
   uvicorn app.main:app --reload
   ```

   Server will be available at: `http://localhost:8000`
   API docs at: `http://localhost:8000/api/docs`

### Frontend Setup

1. **Navigate to frontend directory:**
   ```bash
   cd frontend
   ```

2. **Install dependencies:**
   ```bash
   npm install
   ```

3. **Run development server:**
   ```bash
   npm run dev
   ```

   Frontend will be available at: `http://localhost:5173`

### Quick Start (Full Stack)

```bash
# Terminal 1 - Backend
cd backend
venv\Scripts\activate
python -m app.main

# Terminal 2 - Frontend
cd frontend
npm run dev
```

---

## 📖 Usage Guide

### 1. Upload a Tender

1. Navigate to **Upload** page
2. Upload a tender PDF document
3. Optionally provide a tender name
4. AI will extract:
   - Tender details
   - Legal, financial, and technical requirements
   - Minimum turnover, net worth, experience requirements

### 2. Upload Bids

1. Go to the tender detail page
2. Upload bid PDFs from each vendor
3. AI will extract:
   - Bidder profile (GST, PAN, CIN)
   - Financial facts (turnover, net worth)
   - Technical facts (equipment, certifications)
   - Experience (past projects)

### 3. Run Evaluation

1. Click **"Run AI Evaluation"** button
2. The system will:
   - Check compliance with tender requirements
   - Verify against external registries
   - Detect fraud indicators (collusion, duplicate contacts)
   - Calculate risk scores
   - Generate AI explanations

### 4. Review Results

Each bidder shows:
- ✅ Qualified / ❌ Not Qualified status
- Compliance breakdown (legal, financial, technical)
- Risk level (LOW / MEDIUM / HIGH)
- Blacklist candidate flag
- AI-generated explanation

### 5. Download Report

- Click **"Download Report"** to get audit-ready HTML/PDF
- Suitable for RTI requests and vigilance review

---

## 🔑 Key Features

### 1. **AI Document Extraction**
- Automatically extracts structured data from unstructured PDFs
- Handles tender conditions, bid proposals, financial statements
- Uses Google Gemini 3 for intelligent extraction

### 2. **Compliance Checking**
- Legal requirements (GST, PAN registration)
- Financial requirements (minimum turnover, net worth)
- Technical requirements (experience, similar projects)
- Rule-based + AI reasoning hybrid approach

### 3. **Fraud Detection**
- **Collusion detection**: Flags suspiciously similar bid prices
- **Duplicate entity detection**: Identifies shared contact information
- **Blacklist enforcement**: Checks against existing blacklist
- **Risk scoring**: 0-100% risk score with color-coded levels

### 4. **External Verification**
- GST registry validation (active/inactive taxpayer)
- Company registry validation (active/dissolved status)
- Blacklist cross-referencing (GST, PAN, CIN, name)

### 5. **Transparency & Explainability**
- Every decision includes:
  - Which rules/clauses were checked
  - Evidence from bidder documents
  - AI-generated natural language explanation
- Audit-ready reports for RTI and CVC

---

## 📊 Database Schema

Key tables:
- `tenders` - Tender documents and requirements
- `bidders` - Vendor information per tender
- `facts` - Extracted financial/technical/experience data
- `compliance_results` - Compliance evaluation outcomes
- `external_check_results` - Registry verification results
- `risk_flags` - Fraud and risk assessment results
- `gst_registry`, `company_registry`, `blacklist_registry` - Mock registries

---

## 🎨 Design Philosophy

### Premium, Modern UX
- **Glassmorphism effects** for depth and elegance
- **Smooth animations** (fade-in, slide-up, hover effects)
- **Rich color palette** with semantic meaning (green=pass, red=fail, yellow=warning)
- **Responsive design** works on desktop and tablets
- **Accessibility** semantic HTML, ARIA labels, keyboard navigation

### Government-Ready
- Professional, trustworthy design
- Clear information hierarchy
- Print-friendly reports
- Compliance with accessibility standards

---

## 🧪 Sample Data

The system includes mock registry data for testing:

**Active Companies:**
- ABC Construction Ltd (GST: 27AABCU9603R1ZM)
- XYZ Builders Pvt Ltd (GST: 29AADCB2230M1ZZ)
- Prime Contractors (GST: 24AAHCS4750F1Z5)
- Reliable Infra (GST: 33AAACZ1234Q1ZX)

**Blacklisted:**
- Dodgy Builders (GST: 07AACCP9481D1Z9) - Inactive taxpayer, dissolved company, blacklisted for fraud

---

## 🔐 Security Considerations

- Input validation on all file uploads
- SQL injection prevention with SQLAlchemy ORM
- CORS configuration for API security
- Environment variables for sensitive data
- PDF file type validation
- File size limits (50MB max)

---

## 🚧 Future Enhancements

- [ ] Real-time collaboration for evaluation committees
- [ ] Integration with actual GST, MCA, and government registries
- [ ] Advanced NLP for clause similarity detection
- [ ] Multi-language support (Hindi, regional languages)
- [ ] Historical analytics and bidder reputation tracking
- [ ] Email notifications for evaluation milestones
- [ ] Role-based access control (evaluators, approvers, auditors)
- [ ] Blockchain-based audit trail

---

## 📜 License

This project is built for educational and demonstration purposes for the Agentathon hackathon.

---

## 👥 Credits

- **Google Gemini 3** - AI extraction and reasoning
- **FastAPI** - High-performance Python API framework
- **React + Vite** - Modern frontend development
- **Tailwind CSS** - Utility-first CSS framework

---

## 🤝 Contributing

This is a hackathon project. For questions or suggestions, please open an issue.

---

## 📞 Support

For technical issues or questions:
- Check the [API Documentation](http://localhost:8000/api/docs) when running locally
- Review the implementation plan in `IMPLEMENTATION_PLAN.md`
- Check console logs for detailed error messages

---

**Built with ❤️ for transparent and fraud-free government procurement**
