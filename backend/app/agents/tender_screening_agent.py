"""Tender Screening Agent - Evaluates scraped tenders against internal policies"""
from sqlalchemy.orm import Session
from typing import Dict, Any, List, Optional
from uuid import UUID
import logging
import json
import os
from datetime import datetime

from app.models import Tender, TenderComplianceResult
from app.services.gemini_service import gemini_service
from app.services.pdf_service import pdf_processor
from app.services.email_service import EmailNotificationService
import requests
import tempfile
import time

logger = logging.getLogger(__name__)

class TenderScreeningAgent:
    """Agent responsible for screening tenders against policies"""
    
    def __init__(self, db: Session):
        self.db = db
        self.policies_text = self._load_policies()
    
    def _load_policies(self) -> str:
        """Load internal policies from markdown file"""
        try:
            # Locate policies.md relative to this file
            current_dir = os.path.dirname(os.path.abspath(__file__))
            policy_path = os.path.join(current_dir, '..', 'data', 'policies.md')
            
            if os.path.exists(policy_path):
                with open(policy_path, 'r', encoding='utf-8') as f:
                    return f.read()
            else:
                logger.error(f"Policy file not found at {policy_path}")
                return "Policy file missing. Review manually."
        except Exception as e:
            logger.error(f"Error loading policies: {e}")
            return "Error loading policies."
    
    async def evaluate_tender(self, tender_id: str) -> Dict[str, Any]:
        """
        Evaluate a single tender against policies
        """
        # Get tender
        tender = self.db.query(Tender).filter(Tender.id == tender_id).first()
        if not tender:
            raise ValueError(f"Tender {tender_id} not found")
        
        logger.info(f"Screening tender: {tender.title}")
        
        # Prepare tender data for AI
        tender_data = {
            "title": tender.title,
            "department": tender.department,
            "organization": tender.organization,
            "value": tender.tender_value,
            "location": tender.location,
            "publish_date": str(tender.publish_date),
            "close_date": str(tender.close_date),
            "status": tender.status
        }
        
        # Extract content from documents
        document_text = ""
        try:
            document_text = self._extract_document_content(tender)
        except Exception as e:
            logger.error(f"Error extracting document content: {e}")
            document_text = "Error extracting documents or no documents available."
        
        # Call Gemini Service
        result = await gemini_service.evaluate_tender_match(
            tender_data, 
            self.policies_text,
            document_text
        )
        
        # Save Result to DB
        self._save_result(tender.id, result)
        
        # Send email notification if tender is rejected
        if result.get('status') == 'REJECT':
            try:
                matched_policies = result.get('matched_policies', [])
                if isinstance(matched_policies, str):
                    try:
                        matched_policies = json.loads(matched_policies)
                    except:
                        matched_policies = []
                
                email_result = EmailNotificationService.send_rejection_notification(
                    tender_id=tender.tender_id,
                    tender_title=tender.title,
                    reasoning=result.get('reasoning', 'No reasoning provided'),
                    risk_score=result.get('risk_score', 0),
                    matched_policies=matched_policies,
                    recipient_email="pamedipagaraphel@gmail.com"
                )
                logger.info(f"Email notification sent for rejected tender {tender.tender_id}: {email_result}")
            except Exception as e:
                logger.error(f"Failed to send email notification: {e}")
        
        return result
    
    def _extract_document_content(self, tender: Tender) -> str:
        """Download and extract text from tender documents (quick extraction)"""
        if not tender.documents:
            return "No documents attached."
            
        full_text = ""
        # Process only first document for speed
        for doc in tender.documents[:1]:
            if not doc.document_url or not doc.document_url.lower().endswith('.pdf'):
                continue
                
            logger.info(f"Quick processing document: {doc.document_name}")
            try:
                # Create temp file
                with tempfile.NamedTemporaryFile(suffix='.pdf', delete=False) as tmp_file:
                    tmp_path = tmp_file.name
                    
                # Download with shorter timeout
                response = requests.get(doc.document_url, verify=False, timeout=5)
                if response.status_code == 200:
                    with open(tmp_path, 'wb') as f:
                        f.write(response.content)
                    
                    # Extract text (limited)
                    text = pdf_processor.extract_text(tmp_path)
                    full_text += f"{text[:5000]}"
                    
                # Cleanup
                if os.path.exists(tmp_path):
                    os.unlink(tmp_path)
                    
                break  # Only process first doc
                    
            except Exception as e:
                logger.error(f"Failed to process doc {doc.document_url}: {e}")
                break
                
        return full_text if full_text else "No extractable text found in documents."
        
    def _save_result(self, tender_id: str, result: Dict[str, Any]):
        """Save or update compliance result in database"""
        try:
            compliance = self.db.query(TenderComplianceResult).filter(
                TenderComplianceResult.tender_id == tender_id
            ).first()
            
            if not compliance:
                compliance = TenderComplianceResult(tender_id=tender_id)
                self.db.add(compliance)
            
            compliance.status = result.get("status", "NEEDS_REVIEW")
            compliance.reasoning = result.get("reasoning", "No reasoning provided")
            compliance.risk_score = result.get("risk_score", 0)
            
            # Store matched policies as JSON string
            matched = result.get("matched_policies", [])
            compliance.matched_policies = json.dumps(matched)
            
            compliance.created_at = datetime.utcnow()
            
            self.db.commit()
            logger.info(f"Saved compliance result for tender {tender_id}: {compliance.status}")
            
        except Exception as e:
            logger.error(f"Error saving compliance result: {e}")
            self.db.rollback()

    async def evaluate_pending_tenders(self, limit: int = 10) -> List[Dict[str, Any]]:
        """Evaluate all tenders that don't have a valid compliance result yet"""
        from sqlalchemy import or_
        
        # Find tenders without compliance result OR with failed evaluation
        tenders = self.db.query(Tender).outerjoin(
            TenderComplianceResult
        ).filter(
            Tender.status == 'OPEN',
            or_(
                TenderComplianceResult.id == None,
                TenderComplianceResult.reasoning.contains("AI Evaluation Failed")
            )
        ).limit(limit).all()
        
        logger.info(f"Found {len(tenders)} pending tenders for screening")
        
        results = []
        for tender in tenders:
            try:
                res = await self.evaluate_tender(tender.id)
                results.append({
                    "tender_id": tender.id,
                    "title": tender.title,
                    "result": res
                })
            except Exception as e:
                logger.error(f"Failed to screen tender {tender.id}: {e}")
        
        return results

def get_tender_screening_agent(db: Session) -> TenderScreeningAgent:
    """Factory function"""
    return TenderScreeningAgent(db)
