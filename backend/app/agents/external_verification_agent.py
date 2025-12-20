"""External Verification Agent - Validates against external registries"""
from sqlalchemy.orm import Session
from typing import Dict, Any, List
from uuid import UUID
import logging

from app.models import Tender, Bidder, ExternalCheckResult, GSTRegistry, CompanyRegistry, BlacklistRegistry

logger = logging.getLogger(__name__)


class ExternalVerificationAgent:
    """Agent responsible for external registry verification"""
    
    def __init__(self, db: Session):
        self.db = db
    
    async def verify_tender_bidders(self, tender_id: UUID) -> List[Dict[str, Any]]:
        """
        Verify all bidders for a tender against external registries
        
        Args:
            tender_id: UUID of the tender
        
        Returns:
            List of verification results for each bidder
        """
        # Get tender
        tender = self.db.query(Tender).filter(Tender.id == tender_id).first()
        if not tender:
            raise ValueError("Tender not found")
        
        # Get all bidders
        bidders = self.db.query(Bidder).filter(Bidder.tender_id == tender_id).all()
        
        results = []
        for bidder in bidders:
            logger.info(f"Verifying bidder: {bidder.name}")
            result = await self._verify_bidder(bidder)
            results.append(result)
        
        return results
    
    async def _verify_bidder(self, bidder: Bidder) -> Dict[str, Any]:
        """Verify a single bidder against external registries"""
        
        # Check GST registry
        is_active_taxpayer = await self._check_gst_registry(bidder.gst)
        
        # Check company registry
        company_status = await self._check_company_registry(bidder.cin)
        
        # Check blacklist
        is_blacklisted = await self._check_blacklist(bidder)
        
        # Create or update external check result
        external_check = self.db.query(ExternalCheckResult).filter(
            ExternalCheckResult.bidder_id == bidder.id
        ).first()
        
        if not external_check:
            external_check = ExternalCheckResult(bidder_id=bidder.id)
            self.db.add(external_check)
        
        external_check.is_active_taxpayer = is_active_taxpayer
        external_check.company_status = company_status
        external_check.is_already_blacklisted = is_blacklisted
        external_check.details = {
            "gst_check": {
                "gst_number": bidder.gst,
                "is_active": is_active_taxpayer
            },
            "company_check": {
                "cin": bidder.cin,
                "status": company_status
            },
            "blacklist_check": {
                "is_blacklisted": is_blacklisted
            }
        }
        
        self.db.commit()
        self.db.refresh(external_check)
        
        return {
            "bidder_id": str(bidder.id),
            "bidder_name": bidder.name,
            "is_active_taxpayer": is_active_taxpayer,
            "company_status": company_status,
            "is_already_blacklisted": is_blacklisted,
            "overall_pass": is_active_taxpayer and company_status == "active" and not is_blacklisted
        }
    
    async def _check_gst_registry(self, gst_number: str) -> bool:
        """Check GST registry for active status"""
        if not gst_number:
            return False
        
        # Query mock GST registry
        registry_entry = self.db.query(GSTRegistry).filter(
            GSTRegistry.gst_number == gst_number
        ).first()
        
        if registry_entry:
            return registry_entry.status == "active"
        
        # If not found in registry, assume inactive
        logger.warning(f"GST {gst_number} not found in registry")
        return False
    
    async def _check_company_registry(self, cin: str) -> str:
        """Check company registry for status"""
        if not cin:
            return "unknown"
        
        # Query mock company registry
        registry_entry = self.db.query(CompanyRegistry).filter(
            CompanyRegistry.cin == cin
        ).first()
        
        if registry_entry:
            return registry_entry.status
        
        # If not found in registry, return unknown
        logger.warning(f"CIN {cin} not found in registry")
        return "unknown"
    
    async def _check_blacklist(self, bidder: Bidder) -> bool:
        """Check if bidder is blacklisted"""
        # Check multiple identifiers
        identifiers = []
        
        if bidder.gst:
            identifiers.append(("gst", bidder.gst))
        if bidder.pan:
            identifiers.append(("pan", bidder.pan))
        if bidder.cin:
            identifiers.append(("cin", bidder.cin))
        if bidder.name:
            identifiers.append(("name", bidder.name))
        
        # Query blacklist for any matching identifier
        for id_type, id_value in identifiers:
            blacklist_entry = self.db.query(BlacklistRegistry).filter(
                BlacklistRegistry.identifier == id_value,
                BlacklistRegistry.identifier_type == id_type
            ).first()
            
            if blacklist_entry:
                logger.warning(f"Bidder {bidder.name} found in blacklist ({id_type}: {id_value})")
                return True
        
        return False


def get_external_verification_agent(db: Session) -> ExternalVerificationAgent:
    """Factory function to get external verification agent"""
    return ExternalVerificationAgent(db)
