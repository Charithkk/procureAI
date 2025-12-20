"""API routes for ingestion endpoints"""
from fastapi import APIRouter, UploadFile, File, Depends, HTTPException, Form
from sqlalchemy.orm import Session
from typing import Optional
from uuid import UUID

from app.database import get_db
from app.agents.ingestion_agent import get_ingestion_agent
from app.schemas import IngestionResponse

router = APIRouter(prefix="/api/ingest", tags=["Ingestion"])


@router.post("/tender", response_model=IngestionResponse)
async def ingest_tender(
    file: UploadFile = File(...),
    tender_name: Optional[str] = Form(None),
    db: Session = Depends(get_db)
):
    """
    Ingest a tender PDF document and extract structured information
    
    - **file**: PDF file of the tender document
    - **tender_name**: Optional name for the tender (will be extracted if not provided)
    """
    # Validate file type
    if not file.filename.endswith('.pdf'):
        raise HTTPException(status_code=400, detail="Only PDF files are supported")
    
    agent = get_ingestion_agent(db)
    result = await agent.ingest_tender_document(file, tender_name)
    
    return IngestionResponse(**result)


@router.post("/bid", response_model=IngestionResponse)
async def ingest_bid(
    file: UploadFile = File(...),
    tender_id: str = Form(...),
    db: Session = Depends(get_db)
):
    """
    Ingest a bidder PDF document and extract structured information
    
    - **file**: PDF file of the bidder's proposal
    - **tender_id**: UUID of the tender this bid is for
    """
    # Validate file type
    if not file.filename.endswith('.pdf'):
        raise HTTPException(status_code=400, detail="Only PDF files are supported")
    
    # Parse UUID
    try:
        tender_uuid = UUID(tender_id)
    except ValueError:
        raise HTTPException(status_code=400, detail="Invalid tender_id format")
    
    agent = get_ingestion_agent(db)
    result = await agent.ingest_bid_document(file, tender_uuid)
    
    return IngestionResponse(**result)
