# ProcureAI - Implementation Plan

## Project Overview
**ProcureAI** is an AI-powered tender evaluation system that helps government procurement teams evaluate vendor bids with transparency, compliance checking, fraud detection, and audit-ready explanations.

## Architecture

### Multi-Agent System
1. **Ingestion & Extraction Agent** - Processes PDFs and extracts structured data
2. **Compliance Evaluation Agent** - Validates against legal, financial, and technical requirements
3. **External Verification Agent** - Checks against external registries and blacklists
4. **Fraud & Risk Agent** - Computes risk scores and identifies blacklist candidates
5. **Explainability & Report Agent** - Generates transparent, audit-ready explanations
6. **Orchestrator** - Coordinates all agents

## Tech Stack

### Backend
- **Framework**: FastAPI (Python 3.11+)
- **Database**: PostgreSQL
- **Vector DB**: Qdrant (for RAG-based clause retrieval)
- **AI Engine**: Google Gemini 3
- **PDF Processing**: PyMuPDF, pdfplumber
- **PDF Generation**: WeasyPrint / ReportLab

### Frontend
- **Framework**: React + Vite
- **Styling**: Tailwind CSS
- **Charts**: Recharts
- **UI**: Modern, premium design with animations

## Database Schema

### Core Tables
```sql
-- Tenders
CREATE TABLE tenders (
    id UUID PRIMARY KEY,
    name VARCHAR(255),
    description TEXT,
    tender_date DATE,
    status VARCHAR(50),
    clauses JSONB,
    created_at TIMESTAMP
);

-- Bidders
CREATE TABLE bidders (
    id UUID PRIMARY KEY,
    tender_id UUID REFERENCES tenders(id),
    name VARCHAR(255),
    gst VARCHAR(50),
    pan VARCHAR(50),
    cin VARCHAR(50),
    contact_info JSONB,
    created_at TIMESTAMP
);

-- Extracted Facts
CREATE TABLE facts (
    id UUID PRIMARY KEY,
    bidder_id UUID REFERENCES bidders(id),
    financial_facts JSONB,
    technical_facts JSONB,
    experience_facts JSONB,
    created_at TIMESTAMP
);

-- Compliance Results
CREATE TABLE compliance_results (
    id UUID PRIMARY KEY,
    bidder_id UUID REFERENCES bidders(id),
    legal_status VARCHAR(50),
    financial_status VARCHAR(50),
    technical_status VARCHAR(50),
    overall_qualified BOOLEAN,
    details JSONB,
    created_at TIMESTAMP
);

-- External Verification
CREATE TABLE external_check_results (
    id UUID PRIMARY KEY,
    bidder_id UUID REFERENCES bidders(id),
    is_active_taxpayer BOOLEAN,
    company_status VARCHAR(50),
    is_already_blacklisted BOOLEAN,
    details JSONB,
    created_at TIMESTAMP
);

-- Risk Flags
CREATE TABLE risk_flags (
    id UUID PRIMARY KEY,
    bidder_id UUID REFERENCES bidders(id),
    risk_score FLOAT,
    risk_level VARCHAR(50),
    blacklist_candidate BOOLEAN,
    risk_reasons TEXT,
    details JSONB,
    created_at TIMESTAMP
);

-- Mock Registries
CREATE TABLE gst_registry (
    gst_number VARCHAR(50) PRIMARY KEY,
    status VARCHAR(20),
    company_name VARCHAR(255)
);

CREATE TABLE company_registry (
    cin VARCHAR(50) PRIMARY KEY,
    status VARCHAR(20),
    company_name VARCHAR(255)
);

CREATE TABLE blacklist_registry (
    id UUID PRIMARY KEY,
    identifier VARCHAR(255),
    identifier_type VARCHAR(50),
    reason TEXT,
    blacklisted_date DATE
);
```

## Implementation Phases

### Phase 1: Project Setup ✓
- [x] Initialize project structure
- [ ] Set up FastAPI backend
- [ ] Set up React frontend with Vite
- [ ] Configure PostgreSQL
- [ ] Configure Qdrant
- [ ] Set up environment variables

### Phase 2: Backend - Core Infrastructure
- [ ] Database models (SQLAlchemy)
- [ ] Database migrations (Alembic)
- [ ] PDF processing utilities
- [ ] Gemini API integration
- [ ] Qdrant vector store setup

### Phase 3: Backend - Agents
- [ ] **Agent 1**: Ingestion & Extraction
  - POST /ingest
  - PDF parsing
  - Gemini extraction
  - Data persistence
  
- [ ] **Agent 2**: Compliance Evaluation
  - POST /tenders/{tender_id}/evaluate/compliance
  - Rules engine
  - RAG-based clause retrieval
  - Gemini reasoning
  
- [ ] **Agent 3**: External Verification
  - POST /tenders/{tender_id}/evaluate/external
  - Registry queries
  - Validation logic
  
- [ ] **Agent 4**: Fraud & Risk
  - POST /tenders/{tender_id}/evaluate/risk
  - Risk scoring
  - Collusion detection
  - Gemini summarization
  
- [ ] **Agent 5**: Explainability & Reports
  - GET /tenders/{tender_id}/evaluation/summary
  - Explanation generation
  - PDF report export
  
- [ ] **Orchestrator**
  - POST /tenders/{tender_id}/run-evaluation
  - Sequential agent execution
  - Result aggregation

### Phase 4: Frontend - UI Components
- [ ] Design system (colors, typography, components)
- [ ] Tender list page
- [ ] Tender detail page
- [ ] Bidder cards with status badges
- [ ] Compliance breakdown view
- [ ] Risk visualization
- [ ] Explanation panels
- [ ] PDF report viewer

### Phase 5: Integration & Testing
- [ ] API integration
- [ ] End-to-end testing
- [ ] Mock data seeding
- [ ] Error handling
- [ ] Loading states

### Phase 6: Polish & Documentation
- [ ] Animations and micro-interactions
- [ ] Responsive design
- [ ] README documentation
- [ ] API documentation (Swagger)
- [ ] Deployment guide

## Key Features

### Transparency & Audit Trail
- Every decision is traceable: rule ID + document evidence + AI explanation
- RTI/CVC-ready PDF reports
- Clear compliance breakdown

### Fraud Detection
- Collusive bidding detection (similar prices)
- Duplicate entity detection (shared contact info)
- Blacklist enforcement
- Risk scoring system

### AI-Powered Intelligence
- Gemini 3 for document understanding
- RAG for clause retrieval
- Natural language explanations
- Automated compliance checking

## Design Principles
1. **Transparency First**: Every decision must be explainable
2. **Compliance Driven**: Government rules are non-negotiable
3. **Fraud Prevention**: Proactive risk detection
4. **Audit Ready**: Defensible to RTI, CVC, and vigilance bodies
5. **Premium UX**: Modern, professional interface

## Next Steps
1. Set up backend structure with FastAPI
2. Create database models and migrations
3. Implement Ingestion Agent (PDF → structured data)
4. Build frontend scaffold with React + Tailwind
5. Iterate on remaining agents
