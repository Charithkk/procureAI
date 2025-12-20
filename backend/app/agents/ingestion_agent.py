"""Ingestion & Extraction Agent - Converts PDFs to structured data"""
from fastapi import UploadFile, HTTPException
from sqlalchemy.orm import Session
from typing import Dict, Any, Optional
import os
import logging
from uuid import UUID

from app.models import Tender, Bidder, Fact
from app.services.pdf_service import pdf_processor
from app.services.gemini_service import gemini_service
from app.config import settings

logger = logging.getLogger(__name__)


class IngestionAgent:
    """Agent responsible for document ingestion and extraction"""
    
    def __init__(self, db: Session):
        self.db = db
    
    async def ingest_tender_document(
        self,
        file: UploadFile,
        tender_name: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Ingest a tender PDF and extract structured information
        
        Args:
            file: Uploaded PDF file
            tender_name: Optional name for the tender
        
        Returns:
            Dict with tender_id and extracted data
        """
        try:
            # Save uploaded file
            file_path = await self._save_upload(file, "tender")
            
            # Extract text from PDF
            logger.info(f"Extracting text from tender PDF: {file_path}")
            text = pdf_processor.extract_text(file_path)
            
            if not text or len(text.strip()) < 100:
                raise HTTPException(
                    status_code=400,
                    detail="Could not extract sufficient text from PDF"
                )
            
            # Extract structured data using Gemini
            logger.info("Extracting structured data using Gemini")
            extracted_data = await gemini_service.extract_tender_info(text)
            
            # Create tender in database
            tender = Tender(
                name=tender_name or extracted_data.get("tender_name", file.filename),
                description=extracted_data.get("description"),
                tender_date=extracted_data.get("tender_date"),
                status="draft",
                clauses=extracted_data.get("clauses", {})
            )
            
            self.db.add(tender)
            self.db.commit()
            self.db.refresh(tender)
            
            logger.info(f"Created tender with ID: {tender.id}")
            
            return {
                "success": True,
                "tender_id": str(tender.id),
                "extracted_data": extracted_data,
                "message": f"Successfully ingested tender: {tender.name}"
            }
            
        except HTTPException:
            raise
        except Exception as e:
            logger.error(f"Error ingesting tender document: {e}")
            self.db.rollback()
            raise HTTPException(
                status_code=500,
                detail=f"Error processing tender document: {str(e)}"
            )
    
    async def ingest_bid_document(
        self,
        file: UploadFile,
        tender_id: UUID
    ) -> Dict[str, Any]:
        """
        Ingest a bidder PDF and extract structured information
        
        Args:
            file: Uploaded PDF file
            tender_id: UUID of the tender this bid is for
        
        Returns:
            Dict with bidder_id and extracted data
        """
        try:
            # Verify tender exists
            tender = self.db.query(Tender).filter(Tender.id == tender_id).first()
            if not tender:
                raise HTTPException(status_code=404, detail="Tender not found")
            
            # Save uploaded file
            file_path = await self._save_upload(file, "bid")
            
            # Extract text from PDF
            logger.info(f"Extracting text from bid PDF: {file_path}")
            text = pdf_processor.extract_text(file_path)
            
            if not text or len(text.strip()) < 100:
                raise HTTPException(
                    status_code=400,
                    detail="Could not extract sufficient text from PDF"
                )
            
            # Extract structured data using Gemini
            logger.info("Extracting structured bidder data using Gemini")
            extracted_data = await gemini_service.extract_bidder_info(text)
            
            # Create bidder in database
            bidder = Bidder(
                tender_id=tender_id,
                name=extracted_data.get("bidder_name", "Unknown Bidder"),
                gst=extracted_data.get("gst_number"),
                pan=extracted_data.get("pan_number"),
                cin=extracted_data.get("cin_number"),
                contact_info=extracted_data.get("contact_info", {}),
                bid_price=extracted_data.get("bid_price")
            )
            
            self.db.add(bidder)
            self.db.flush()  # Get bidder.id without committing
            
            # Create facts entry
            fact = Fact(
                bidder_id=bidder.id,
                financial_facts=extracted_data.get("financial_facts", {}),
                technical_facts=extracted_data.get("technical_facts", {}),
                experience_facts=extracted_data.get("experience_facts", {})
            )
            
            self.db.add(fact)
            self.db.commit()
            self.db.refresh(bidder)
            
            logger.info(f"Created bidder with ID: {bidder.id}")
            
            return {
                "success": True,
                "bidder_id": str(bidder.id),
                "tender_id": str(tender_id),
                "extracted_data": extracted_data,
                "message": f"Successfully ingested bid from: {bidder.name}"
            }
            
        except HTTPException:
            raise
        except Exception as e:
            logger.error(f"Error ingesting bid document: {e}")
            self.db.rollback()
            raise HTTPException(
                status_code=500,
                detail=f"Error processing bid document: {str(e)}"
            )
    
    async def _save_upload(self, file: UploadFile, doc_type: str) -> str:
        """Save uploaded file to disk"""
        # Create upload directory if it doesn't exist
        os.makedirs(settings.UPLOAD_DIR, exist_ok=True)
        
        # Generate unique filename
        import uuid
        unique_id = str(uuid.uuid4())[:8]
        filename = f"{doc_type}_{unique_id}_{file.filename}"
        file_path = os.path.join(settings.UPLOAD_DIR, filename)
        
        # Save file
        with open(file_path, "wb") as f:
            content = await file.read()
            f.write(content)
        
        return file_path


def get_ingestion_agent(db: Session) -> IngestionAgent:
    """Factory function to get ingestion agent"""
    return IngestionAgent(db)
