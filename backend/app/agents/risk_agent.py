"""Fraud & Risk Agent - Computes risk scores and detects fraud indicators"""
from sqlalchemy.orm import Session
from typing import Dict, Any, List
from uuid import UUID
import logging

from app.models import Tender, Bidder, RiskFlag, ExternalCheckResult, ComplianceResult
from app.services.gemini_service import gemini_service

logger = logging.getLogger(__name__)


class RiskAgent:
    """Agent responsible for fraud detection and risk assessment"""
    
    def __init__(self, db: Session):
        self.db = db
    
    async def assess_tender_risks(self, tender_id: UUID) -> List[Dict[str, Any]]:
        """
        Assess fraud and risk for all bidders in a tender
        
        Args:
            tender_id: UUID of the tender
        
        Returns:
            List of risk assessments for each bidder
        """
        # Get tender
        tender = self.db.query(Tender).filter(Tender.id == tender_id).first()
        if not tender:
            raise ValueError("Tender not found")
        
        # Get all bidders
        bidders = self.db.query(Bidder).filter(Bidder.tender_id == tender_id).all()
        
        # Get all bid prices for collusion detection
        bid_prices = {b.id: b.bid_price for b in bidders if b.bid_price}
        
        results = []
        for bidder in bidders:
            logger.info(f"Assessing risk for bidder: {bidder.name}")
            result = await self._assess_bidder_risk(bidder, bid_prices)
            results.append(result)
        
        return results
    
    async def _assess_bidder_risk(
        self,
        bidder: Bidder,
        all_bid_prices: Dict[UUID, float]
    ) -> Dict[str, Any]:
        """Assess risk for a single bidder"""
        
        risk_score = 0.0
        risk_indicators = []
        
        # Get external check and compliance results
        external_check = self.db.query(ExternalCheckResult).filter(
            ExternalCheckResult.bidder_id == bidder.id
        ).first()
        
        compliance = self.db.query(ComplianceResult).filter(
            ComplianceResult.bidder_id == bidder.id
        ).first()
        
        # Check 1: Already blacklisted
        if external_check and external_check.is_already_blacklisted:
            risk_score += 0.5
            risk_indicators.append("Bidder is already blacklisted in another tender")
        
        # Check 2: Inactive taxpayer
        if external_check and not external_check.is_active_taxpayer:
            risk_score += 0.2
            risk_indicators.append("GST registration is inactive")
        
        # Check 3: Company dissolved/inactive
        if external_check and external_check.company_status in ["dissolved", "inactive"]:
            risk_score += 0.2
            risk_indicators.append(f"Company status is {external_check.company_status}")
        
        # Check 4: Failed compliance but low price (suspicious)
        if compliance and not compliance.overall_qualified and bidder.bid_price:
            # Check if price is below average
            avg_price = sum(all_bid_prices.values()) / len(all_bid_prices) if all_bid_prices else 0
            if avg_price > 0 and bidder.bid_price < avg_price * 0.9:
                risk_score += 0.3
                risk_indicators.append("Failed compliance but submitted suspiciously low bid price")
        
        # Check 5: Price collusion detection
        collusion_detected = await self._detect_price_collusion(bidder, all_bid_prices)
        if collusion_detected:
            risk_score += 0.4
            risk_indicators.append("Bid price is suspiciously similar to other bidders (possible collusion)")
        
        # Check 6: Duplicate contact information
        duplicate_contact = await self._check_duplicate_contact(bidder)
        if duplicate_contact:
            risk_score += 0.3
            risk_indicators.append(f"Shares contact information with other bidder: {duplicate_contact}")
        
        # Cap risk score at 1.0
        risk_score = min(risk_score, 1.0)
        
        # Determine risk level
        if risk_score >= 0.7:
            risk_level = "HIGH"
        elif risk_score >= 0.4:
            risk_level = "MEDIUM"
        else:
            risk_level = "LOW"
        
        # Determine if blacklist candidate
        blacklist_candidate = risk_score >= 0.7 and len(risk_indicators) >= 2
        
        # Generate AI explanation
        if risk_indicators:
            risk_reasons = await gemini_service.generate_risk_explanation(
                risk_indicators,
                risk_score
            )
        else:
            risk_reasons = "No significant risk indicators found. Bidder appears legitimate."
        
        # Create or update risk flag
        risk_flag = self.db.query(RiskFlag).filter(
            RiskFlag.bidder_id == bidder.id
        ).first()
        
        if not risk_flag:
            risk_flag = RiskFlag(bidder_id=bidder.id)
            self.db.add(risk_flag)
        
        risk_flag.risk_score = risk_score
        risk_flag.risk_level = risk_level
        risk_flag.blacklist_candidate = blacklist_candidate
        risk_flag.risk_reasons = risk_reasons
        risk_flag.details = {
            "indicators": risk_indicators,
            "score_breakdown": {
                "blacklisted": external_check.is_already_blacklisted if external_check else False,
                "inactive_taxpayer": not external_check.is_active_taxpayer if external_check else False,
                "collusion_detected": collusion_detected,
                "duplicate_contact": duplicate_contact is not None
            }
        }
        
        self.db.commit()
        self.db.refresh(risk_flag)
        
        return {
            "bidder_id": str(bidder.id),
            "bidder_name": bidder.name,
            "risk_score": risk_score,
            "risk_level": risk_level,
            "blacklist_candidate": blacklist_candidate,
            "risk_reasons": risk_reasons,
            "risk_indicators": risk_indicators
        }
    
    async def _detect_price_collusion(
        self,
        bidder: Bidder,
        all_bid_prices: Dict[UUID, float]
    ) -> bool:
        """Detect if bid prices are suspiciously similar"""
        if not bidder.bid_price or bidder.id not in all_bid_prices:
            return False
        
        similar_threshold = 0.02  # 2% similarity threshold
        
        for other_bidder_id, other_price in all_bid_prices.items():
            if other_bidder_id == bidder.id:
                continue
            
            # Calculate price difference percentage
            price_diff = abs(bidder.bid_price - other_price) / bidder.bid_price
            
            if price_diff < similar_threshold:
                logger.warning(
                    f"Possible collusion: Bidder {bidder.id} price {bidder.bid_price} "
                    f"is within {price_diff*100:.2f}% of bidder {other_bidder_id} price {other_price}"
                )
                return True
        
        return False
    
    async def _check_duplicate_contact(self, bidder: Bidder) -> str:
        """Check if bidder shares contact info with others in same tender"""
        if not bidder.contact_info:
            return None
        
        email = bidder.contact_info.get("email")
        phone = bidder.contact_info.get("phone")
        
        if not email and not phone:
            return None
        
        # Find other bidders in same tender
        other_bidders = self.db.query(Bidder).filter(
            Bidder.tender_id == bidder.tender_id,
            Bidder.id != bidder.id
        ).all()
        
        for other in other_bidders:
            if not other.contact_info:
                continue
            
            # Check email match
            if email and other.contact_info.get("email") == email:
                return other.name
            
            # Check phone match
            if phone and other.contact_info.get("phone") == phone:
                return other.name
        
        return None


def get_risk_agent(db: Session) -> RiskAgent:
    """Factory function to get risk agent"""
    return RiskAgent(db)
