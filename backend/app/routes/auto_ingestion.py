"""Routes for automated tender ingestion via email and web scraping"""
from fastapi import APIRouter, Depends, HTTPException, BackgroundTasks
from sqlalchemy.orm import Session
from typing import List
import logging

from app.database import get_db
from app.schemas import TenderResponse, TenderCreate
from app.services.email_service import get_email_service
from app.services.scraping_service import get_scraping_service
from app.agents.ingestion_agent import IngestionAgent
from app.models import Tender
import uuid
from datetime import datetime

router = APIRouter(prefix="/api/auto-ingestion", tags=["Auto Ingestion"])
logger = logging.getLogger(__name__)

@router.post("/scan-emails", response_model=dict)
async def scan_emails_for_tenders(
    background_tasks: BackgroundTasks,
    db: Session = Depends(get_db)
):
    """
    Scan email inbox for tender documents and auto-import them
    """
    email_service = get_email_service()
    
    if not email_service:
        raise HTTPException(
            status_code=503,
            detail="Email service not configured. Add EMAIL_USER and EMAIL_PASSWORD to .env"
        )
    
    try:
        # Fetch tender emails
        tender_emails = email_service.fetch_tender_emails(unread_only=True)
        
        imported_count = 0
        ingestion_agent = IngestionAgent()
        
        for email_data in tender_emails:
            try:
                # Process first PDF attachment as tender document
                if email_data['attachments']:
                    attachment = email_data['attachments'][0]
                    
                    # Create tender name from email subject
                    tender_name = email_data['subject']
                    
                    # Save PDF and extract using Gemini
                    pdf_bytes = attachment['data']
                    
                    # Process tender with ingestion agent
                    tender_data = await ingestion_agent.process_tender_pdf(
                        pdf_bytes=pdf_bytes,
                        tender_name=tender_name,
                        db=db
                    )
                    
                    # Mark email as processed
                    email_service.mark_as_processed(email_data['email_id'])
                    
                    imported_count += 1
                    logger.info(f"Imported tender from email: {tender_name}")
                    
            except Exception as e:
                logger.error(f"Error processing tender email: {e}")
                continue
        
        return {
            "status": "success",
            "message": f"Scanned emails and imported {imported_count} tenders",
            "emails_found": len(tender_emails),
            "tenders_imported": imported_count
        }
        
    except Exception as e:
        logger.error(f"Error scanning emails: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/scrape-portals", response_model=dict)
async def scrape_government_portals(
    max_per_portal: int = 5,
    db: Session = Depends(get_db)
):
    """
    Scrape government tender portals and import new tenders
    """
    try:
        scraping_service = get_scraping_service()
        
        # Scrape all portals
        scraped_tenders = scraping_service.scrape_all_portals(max_per_portal)
        
        imported_count = 0
        
        for tender_data in scraped_tenders:
            try:
                # Check if tender already exists
                existing = db.query(Tender).filter(
                    Tender.name == tender_data['tender_id']
                ).first()
                
                if existing:
                    logger.info(f"Tender already exists: {tender_data['tender_id']}")
                    continue
                
                # Create tender in database
                tender = Tender(
                    id=str(uuid.uuid4()),
                    name=tender_data['tender_id'],
                    description=f"{tender_data['title']}\n\n{tender_data['description']}",
                    tender_date=datetime.now(),
                    status='draft',
                    clauses={
                        'source': tender_data['source'],
                        'department': tender_data['department'],
                        'published_date': tender_data['published_date'],
                        'closing_date': tender_data['closing_date'],
                        'estimated_value': tender_data['estimated_value'],
                        'document_url': tender_data['document_url']
                    }
                )
                
                db.add(tender)
                db.commit()
                imported_count += 1
                
                logger.info(f"Imported tender from portal: {tender_data['tender_id']}")
                
            except Exception as e:
                logger.error(f"Error importing tender: {e}")
                db.rollback()
                continue
        
        return {
            "status": "success",
            "message": f"Scraped portals and imported {imported_count} new tenders",
            "tenders_found": len(scraped_tenders),
            "tenders_imported": imported_count,
            "tenders": scraped_tenders
        }
        
    except Exception as e:
        logger.error(f"Error scraping portals: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/sources", response_model=dict)
async def get_ingestion_sources():
    """
    Get configured ingestion sources and their status
    """
    email_service = get_email_service()
    
    return {
        "sources": [
            {
                "name": "Email Ingestion",
                "enabled": email_service is not None,
                "description": "Automatic import from email attachments",
                "status": "configured" if email_service else "not_configured"
            },
            {
                "name": "GeM Portal Scraping",
                "enabled": True,
                "description": "Government e-Marketplace tender notices",
                "status": "active"
            },
            {
                "name": "e-Procurement Portal",
                "enabled": True,
                "description": "State e-procurement tender notices",
                "status": "active"
            }
        ]
    }
