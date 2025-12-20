# ProcureAI System Architecture

## 🎯 Overview

ProcureAI is a multi-agent AI system designed to automate and enhance government procurement tender evaluation with transparency, fraud detection, and audit-ready reporting.

```
┌─────────────────────────────────────────────────────────────┐
│                        USER INTERFACE                        │
│              (React + Tailwind CSS Frontend)                 │
├─────────────────────────────────────────────────────────────┤
│  Dashboard  │  Tender List  │  Tender Detail  │  Upload     │
└──────────────────────┬──────────────────────────────────────┘
                       │
                       │ REST API
                       │
┌──────────────────────▼──────────────────────────────────────┐
│                   FASTAPI BACKEND                            │
├──────────────────────────────────────────────────────────────┤
│                                                              │
│  ┌────────────────────────────────────────────────────┐    │
│  │           ORCHESTRATOR (Coordinator)               │    │
│  └───────┬────────────────────────────────────┬───────┘    │
│          │                                    │            │
│  ┌───────▼──────────┐                ┌───────▼──────────┐  │
│  │  AGENT 1:        │                │  AGENT 2:        │  │
│  │  Ingestion &     │                │  Compliance      │  │
│  │  Extraction      │                │  Evaluation      │  │
│  │                  │                │                  │  │
│  │  • PDF → Text    │                │  • Legal Check   │  │
│  │  • Gemini AI     │                │  • Financial     │  │
│  │  • Extract Facts │                │  • Technical     │  │
│  └───────┬──────────┘                │  • Rule Engine   │  │
│          │                           └───────┬──────────┘  │
│  ┌───────▼──────────┐                ┌───────▼──────────┐  │
│  │  AGENT 3:        │                │  AGENT 4:        │  │
│  │  External        │                │  Fraud & Risk    │  │
│  │  Verification    │                │  Assessment      │  │
│  │                  │                │                  │  │
│  │  • GST Registry  │                │  • Collusion     │  │
│  │  • Company Reg   │                │  • Duplicates    │  │
│  │  • Blacklist     │                │  • Risk Score    │  │
│  └───────┬──────────┘                │  • AI Explain    │  │
│          │                           └───────┬──────────┘  │
│  ┌───────▼────────────────────────────────┬──▼──────────┐  │
│  │            AGENT 5: Explainability                   │  │
│  │            & Report Generation                       │  │
│  │                                                      │  │
│  │  • Aggregate Results                                │  │
│  │  • Gemini AI Explanations                          │  │
│  │  • PDF Report Generation                           │  │
│  └──────────────────────────────────────────────────────┘  │
│                                                              │
└──────────────────────┬──────────────────────────────────────┘
                       │
        ┌──────────────┼──────────────┐
        │              │              │
┌───────▼──────┐  ┌────▼────┐  ┌─────▼──────┐
│ PostgreSQL   │  │Gemini 3 │  │  Qdrant    │
│              │  │   AI    │  │  Vector    │
│ • Tenders    │  │         │  │   Store    │
│ • Bidders    │  │ Extract │  │            │
│ • Facts      │  │ Reason  │  │  Clauses   │
│ • Results    │  │ Explain │  │  Policies  │
└──────────────┘  └─────────┘  └────────────┘
```

## 📊 Data Flow

### 1️⃣ Document Ingestion
```
PDF Upload → PDF Parser → Gemini AI → Structured JSON → Database
```

**Tender PDF:**
- Name, Description, Date
- Legal Requirements
- Financial Requirements (turnover, net worth)
- Technical Requirements (experience, projects)

**Bid PDF:**
- Bidder Details (GST, PAN, CIN)
- Financial Facts (turnover, net worth)
- Technical Facts (equipment, certifications)
- Experience Facts (past projects)

### 2️⃣ Compliance Evaluation
```
Tender Clauses + Bidder Facts → Rule Engine → Gemini AI Reasoning → Compliance Status
```

**Checks:**
- ✓ Legal: GST, PAN registration
- ✓ Financial: Minimum turnover, net worth
- ✓ Technical: Experience years, similar projects

**Output:** PASS / FAIL / PARTIAL for each category

### 3️⃣ External Verification
```
Bidder Identifiers → Mock Registries → Verification Result
```

**Checks:**
- GST Registry (active/inactive taxpayer)
- Company Registry (active/dissolved)
- Blacklist Registry (previously blacklisted?)

### 4️⃣ Fraud & Risk Assessment
```
All Bidders Data → Risk Rules → Gemini AI → Risk Score & Explanation
```

**Fraud Indicators:**
- Similar bid prices (collusion)
- Shared contact info (duplicate entities)
- Already blacklisted
- Failed compliance + low price

**Risk Score:** 0.0 (low) to 1.0 (high)

### 5️⃣ Explanation Generation
```
All Results → Gemini AI → Natural Language Explanation → PDF Report
```

**Outputs:**
- Why bidder qualified/not qualified
- Which rules passed/failed
- Risk assessment reasoning
- Blacklist recommendations

## 🛠️ Technology Details

### Backend Stack
| Component | Technology | Purpose |
|-----------|-----------|---------|
| Framework | FastAPI | High-performance async API |
| Database | PostgreSQL | Relational data storage |
| Vector DB | Qdrant | Clause/policy similarity search |
| AI Engine | Google Gemini 3 | Document understanding & reasoning |
| PDF Parser | PyMuPDF, pdfplumber | Text extraction |
| ORM | SQLAlchemy | Database models |

### Frontend Stack
| Component | Technology | Purpose |
|-----------|-----------|---------|
| Framework | React 18 | UI components |
| Build Tool | Vite | Fast dev server & bundling |
| Styling | Tailwind CSS | Utility-first styling |
| Charts | Recharts | Data visualization |
| HTTP Client | Axios | API communication |
| Routing | React Router | Client-side navigation |

## 🔄 Agent Workflow

```mermaid
graph TD
    A[Upload Tender PDF] --> B[Ingestion Agent]
    B --> C[Store Tender in DB]
    D[Upload Bid PDFs] --> E[Ingestion Agent]
    E --> F[Store Bidders + Facts]
    F --> G[User Clicks 'Run Evaluation']
    G --> H[Orchestrator]
    
    H --> I[Compliance Agent]
    I --> J[External Verification Agent]
    J --> K[Risk Agent]
    K --> L[Explainability Agent]
    
    I --> M[(Compliance Results)]
    J --> N[(External Check Results)]
    K --> O[(Risk Flags)]
    L --> P[Final Summary + Report]
    
    P --> Q[Display to User]
```

## 🎨 Frontend Architecture

```
src/
├── main.jsx              # React entry point
├── App.jsx               # Main app with routing
├── index.css             # Tailwind + custom styles
├── components/
│   └── Layout.jsx        # Header, nav, footer
├── pages/
│   ├── Dashboard.jsx     # Stats & quick actions
│   ├── TenderList.jsx    # All tenders with filters
│   ├── TenderDetail.jsx  # Tender + bidders + evaluation
│   └── UploadTender.jsx  # Upload new tender
└── services/
    └── api.js            # Axios API client
```

## 💾 Database Schema

```sql
tenders
├── id (UUID, PK)
├── name
├── description
├── tender_date
├── status (draft/evaluating/completed)
└── clauses (JSON)

bidders
├── id (UUID, PK)
├── tender_id (FK)
├── name
├── gst, pan, cin
├── contact_info (JSON)
└── bid_price

facts
├── id (UUID, PK)
├── bidder_id (FK, unique)
├── financial_facts (JSON)
├── technical_facts (JSON)
└── experience_facts (JSON)

compliance_results
├── id (UUID, PK)
├── bidder_id (FK, unique)
├── legal_status
├── financial_status
├── technical_status
├── overall_qualified
└── details (JSON)

risk_flags
├── id (UUID, PK)
├── bidder_id (FK, unique)
├── risk_score
├── risk_level
├── blacklist_candidate
└── risk_reasons
```

## 🔐 Security Features

- ✅ Input validation (file type, size)
- ✅ SQL injection prevention (SQLAlchemy ORM)
- ✅ CORS configuration
- ✅ Environment variable for secrets
- ✅ Request size limits
- ✅ Error handling with safe messages

## 📈 Scalability Considerations

For production deployment:

1. **Database:** Use connection pooling, read replicas
2. **API:** Load balancing, rate limiting
3. **Files:** Cloud storage (S3, GCS) instead of local disk
4. **Vector DB:** Dedicated Qdrant cluster
5. **AI:** API key rotation, usage monitoring
6. **Caching:** Redis for frequently accessed data

## 🎯 Key Differentiators

1. **Multi-Agent Architecture:** Specialized agents for each task
2. **Transparency:** Every decision explained with evidence
3. **Fraud Detection:** Proactive collusion and duplicate detection
4. **Audit-Ready:** RTI/CVC compliant reports
5. **AI-Powered:** Not just rules, but intelligent reasoning
6. **End-to-End:** From PDF upload to final report

---

**Built for transparent, efficient, and fraud-free government procurement** 🚀
