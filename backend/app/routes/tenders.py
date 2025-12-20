"""API routes for Telangana tender management"""
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from sqlalchemy import desc
from typing import List, Optional, Dict, Any
from datetime import datetime

from app.database import get_db
from app.models import Tender, TenderDocument, ScraperLog
from app.services.scraper_manager import TenderScraperManager
from pydantic import BaseModel

router = APIRouter(prefix="/api/tenders", tags=["Tenders"])

# Pydantic models for API responses
class TenderResponse(BaseModel):
    id: str
    tender_id: str
    title: str
    department: Optional[str]
    publish_date: Optional[datetime]
    close_date: Optional[datetime]
    status: str
    detail_url: Optional[str]
    last_updated: datetime
    
    class Config:
        from_attributes = True


class TenderDocumentResponse(BaseModel):
    id: str
    document_name: str
    document_url: str
    document_type: Optional[str]
    
    class Config:
        from_attributes = True


class TenderDetailResponse(BaseModel):
    id: str
    tender_id: str
    title: str
    department: Optional[str]
    organization: Optional[str]
    publish_date: Optional[datetime]
    close_date: Optional[datetime]
    status: str
    detail_url: Optional[str]
    tender_value: Optional[str]
    location: Optional[str]
    documents: List[TenderDocumentResponse]
    last_updated: datetime
    
    class Config:
        from_attributes = True


@router.get("/", response_model=List[TenderResponse])
def get_all_tenders(
    status: Optional[str] = Query(None, description="Filter by status: OPEN, CLOSED, CANCELLED"),
    department: Optional[str] = Query(None, description="Filter by department"),
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db)
):
    """
    Get list of all tenders with optional filters
    """
    query = db.query(Tender)
    
    # Apply filters
    if status:
        query = query.filter(Tender.status == status.upper())
    
    if department:
        query = query.filter(Tender.department.ilike(f"%{department}%"))
    
    # Order by publish date descending (newest first)
    query = query.order_by(desc(Tender.publish_date))
    
    # Pagination
    tenders = query.offset(skip).limit(limit).all()
    
    return tenders


@router.get("/{tender_id}", response_model=TenderDetailResponse)
def get_tender_detail(
    tender_id: str,
    db: Session = Depends(get_db)
):
    """
    Get detailed information for a specific tender including documents
    """
    tender = db.query(Tender).filter(Tender.id == tender_id).first()
    
    if not tender:
        raise HTTPException(status_code=404, detail="Tender not found")
    
    return tender


@router.get("/by-tender-id/{official_tender_id}", response_model=TenderDetailResponse)
def get_tender_by_official_id(
    official_tender_id: str,
    db: Session = Depends(get_db)
):
    """
    Get tender by official Telangana tender ID
    """
    tender = db.query(Tender).filter(Tender.tender_id == official_tender_id).first()
    
    if not tender:
        raise HTTPException(status_code=404, detail="Tender not found")
    
    return tender


@router.post("/scrape-now")
def trigger_scrape(db: Session = Depends(get_db)):
    """
    Manually trigger tender scraping
    """
    try:
        manager = TenderScraperManager(db)
        result = manager.run_full_scrape()
        
        return {
            "status": "success",
            "message": "Scraping completed",
            "stats": result.get('stats'),
            "duration_seconds": result.get('duration')
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Scraping failed: {str(e)}")


@router.get("/scraper/logs")
def get_scraper_logs(
    limit: int = 10,
    db: Session = Depends(get_db)
):
    """
    Get scraper execution logs
    """
    logs = db.query(ScraperLog).order_by(desc(ScraperLog.scrape_time)).limit(limit).all()
    
    return [
        {
            "id": log.id,
            "scrape_time": log.scrape_time,
            "status": log.status,
            "tenders_found": log.tenders_found,
            "tenders_added": log.tenders_added,
            "tenders_updated": log.tenders_updated,
            "tenders_closed": log.tenders_closed,
            "duration_seconds": log.duration_seconds,
            "error_message": log.error_message
        }
        for log in logs
    ]


@router.get("/stats/summary")
def get_tender_stats(db: Session = Depends(get_db)):
    """
    Get summary statistics
    """
    total = db.query(Tender).count()
    open_count = db.query(Tender).filter(Tender.status == 'OPEN').count()
    closed_count = db.query(Tender).filter(Tender.status == 'CLOSED').count()
    
    return {
        "total_tenders": total,
        "open_tenders": open_count,
        "closed_tenders": closed_count,
        "departments": db.query(Tender.department).distinct().count()
    }


# ---------------- Compliance & Screening Routes ----------------

from app.models import TenderComplianceResult
from app.agents.tender_screening_agent import get_tender_screening_agent
import json

class ComplianceResultResponse(BaseModel):
    id: str
    tender_id: str
    status: str
    reasoning: Optional[str]
    matched_policies: Optional[str]
    risk_score: int
    created_at: datetime
    
    class Config:
        from_attributes = True

@router.post("/{tender_id}/evaluate", response_model=Dict[str, Any])
async def evaluate_tender(
    tender_id: str,
    db: Session = Depends(get_db)
):
    """
    Evaluate a specific tender against internal policies
    """
    try:
        agent = get_tender_screening_agent(db)
        result = await agent.evaluate_tender(tender_id)
        return result
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/{tender_id}/compliance", response_model=Optional[ComplianceResultResponse])
def get_tender_compliance(
    tender_id: str,
    db: Session = Depends(get_db)
):
    """
    Get existing compliance result for a tender
    """
    result = db.query(TenderComplianceResult).filter(
        TenderComplianceResult.tender_id == tender_id
    ).first()
    
    if not result:
        return None
        
    return result

@router.post("/evaluate-pending")
async def evaluate_pending_tenders(
    limit: int = 10,
    db: Session = Depends(get_db)
):
    """
    Evaluate all pending open tenders (batch)
    """
    try:
        agent = get_tender_screening_agent(db)
        results = await agent.evaluate_pending_tenders(limit)
        return {
            "status": "success",
            "processed_count": len(results),
            "results": results
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
