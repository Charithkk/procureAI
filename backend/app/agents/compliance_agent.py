"""Compliance Evaluation Agent - Evaluates bidders against tender requirements"""
from sqlalchemy.orm import Session
from typing import Dict, Any, List
from uuid import UUID
import logging

from app.models import Tender, Bidder, Fact, ComplianceResult
from app.services.gemini_service import gemini_service

logger = logging.getLogger(__name__)


class ComplianceAgent:
    """Agent responsible for compliance evaluation"""
    
    def __init__(self, db: Session):
        self.db = db
    
    async def evaluate_tender_compliance(self, tender_id: UUID) -> List[Dict[str, Any]]:
        """
        Evaluate all bidders for a tender against compliance requirements
        
        Args:
            tender_id: UUID of the tender
        
        Returns:
            List of compliance results for each bidder
        """
        # Get tender
        tender = self.db.query(Tender).filter(Tender.id == tender_id).first()
        if not tender:
            raise ValueError("Tender not found")
        
        # Get all bidders with facts
        bidders = self.db.query(Bidder).filter(Bidder.tender_id == tender_id).all()
        
        results = []
        for bidder in bidders:
            logger.info(f"Evaluating compliance for bidder: {bidder.name}")
            result = await self._evaluate_bidder(bidder, tender)
            results.append(result)
        
        return results
    
    async def _evaluate_bidder(
        self,
        bidder: Bidder,
        tender: Tender
    ) -> Dict[str, Any]:
        """Evaluate a single bidder against tender requirements"""
        
        # Get bidder facts
        fact = self.db.query(Fact).filter(Fact.bidder_id == bidder.id).first()
        if not fact:
            logger.warning(f"No facts found for bidder {bidder.id}")
            fact_data = {}
        else:
            fact_data = {
                "financial": fact.financial_facts or {},
                "technical": fact.technical_facts or {},
                "experience": fact.experience_facts or {}
            }
        
        clauses = tender.clauses or {}
        
        # Evaluate legal compliance
        legal_result = await self._evaluate_legal(bidder, clauses)
        
        # Evaluate financial compliance
        financial_result = await self._evaluate_financial(
            fact_data.get("financial", {}),
            clauses
        )
        
        # Evaluate technical compliance
        technical_result = await self._evaluate_technical(
            fact_data.get("technical", {}),
            fact_data.get("experience", {}),
            clauses
        )
        
        # Determine overall qualification
        overall_qualified = (
            legal_result["status"] == "PASS" and
            financial_result["status"] == "PASS" and
            technical_result["status"] == "PASS"
        )
        
        # Create or update compliance result
        compliance = self.db.query(ComplianceResult).filter(
            ComplianceResult.bidder_id == bidder.id
        ).first()
        
        if not compliance:
            compliance = ComplianceResult(bidder_id=bidder.id)
            self.db.add(compliance)
        
        compliance.legal_status = legal_result["status"]
        compliance.financial_status = financial_result["status"]
        compliance.technical_status = technical_result["status"]
        compliance.overall_qualified = overall_qualified
        compliance.details = {
            "legal": legal_result,
            "financial": financial_result,
            "technical": technical_result
        }
        
        self.db.commit()
        self.db.refresh(compliance)
        
        return {
            "bidder_id": str(bidder.id),
            "bidder_name": bidder.name,
            "legal": legal_result,
            "financial": financial_result,
            "technical": technical_result,
            "overall_qualified": overall_qualified
        }
    
    async def _evaluate_legal(
        self,
        bidder: Bidder,
        clauses: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Evaluate legal compliance"""
        checks = []
        
        # Check GST
        if bidder.gst:
            checks.append({
                "criterion": "GST Registration",
                "status": "PASS",
                "reasoning": f"Bidder has valid GST number: {bidder.gst}",
                "clause_ids": ["LEGAL-001"]
            })
        else:
            checks.append({
                "criterion": "GST Registration",
                "status": "FAIL",
                "reasoning": "GST number not provided",
                "clause_ids": ["LEGAL-001"]
            })
        
        # Check PAN
        if bidder.pan:
            checks.append({
                "criterion": "PAN Registration",
                "status": "PASS",
                "reasoning": f"Bidder has valid PAN: {bidder.pan}",
                "clause_ids": ["LEGAL-002"]
            })
        else:
            checks.append({
                "criterion": "PAN Registration",
                "status": "FAIL",
                "reasoning": "PAN not provided",
                "clause_ids": ["LEGAL-002"]
            })
        
        # Determine overall legal status
        failed_checks = [c for c in checks if c["status"] == "FAIL"]
        if failed_checks:
            status = "FAIL"
        else:
            status = "PASS"
        
        return {
            "status": status,
            "checks": checks,
            "summary": f"{len(checks) - len(failed_checks)}/{len(checks)} legal requirements met"
        }
    
    async def _evaluate_financial(
        self,
        financial_facts: Dict[str, Any],
        clauses: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Evaluate financial compliance"""
        checks = []
        
        # Get requirements from clauses
        min_turnover = clauses.get("minimum_turnover")
        min_net_worth = clauses.get("minimum_net_worth")
        
        # Check turnover
        if min_turnover:
            bidder_turnover = financial_facts.get("average_annual_turnover")
            if bidder_turnover and bidder_turnover >= min_turnover:
                checks.append({
                    "criterion": "Minimum Turnover",
                    "status": "PASS",
                    "reasoning": f"Bidder turnover ₹{bidder_turnover} meets minimum ₹{min_turnover}",
                    "clause_ids": ["FIN-001"]
                })
            else:
                checks.append({
                    "criterion": "Minimum Turnover",
                    "status": "FAIL",
                    "reasoning": f"Bidder turnover ₹{bidder_turnover or 0} below minimum ₹{min_turnover}",
                    "clause_ids": ["FIN-001"]
                })
        
        # Check net worth
        if min_net_worth:
            bidder_net_worth = financial_facts.get("net_worth")
            if bidder_net_worth and bidder_net_worth >= min_net_worth:
                checks.append({
                    "criterion": "Minimum Net Worth",
                    "status": "PASS",
                    "reasoning": f"Bidder net worth ₹{bidder_net_worth} meets minimum ₹{min_net_worth}",
                    "clause_ids": ["FIN-002"]
                })
            else:
                checks.append({
                    "criterion": "Minimum Net Worth",
                    "status": "FAIL",
                    "reasoning": f"Bidder net worth ₹{bidder_net_worth or 0} below minimum ₹{min_net_worth}",
                    "clause_ids": ["FIN-002"]
                })
        
        # Determine overall financial status
        failed_checks = [c for c in checks if c["status"] == "FAIL"]
        if failed_checks:
            status = "FAIL"
        elif not checks:
            status = "PASS"  # No requirements
        else:
            status = "PASS"
        
        return {
            "status": status,
            "checks": checks,
            "summary": f"{len(checks) - len(failed_checks)}/{len(checks)} financial requirements met" if checks else "No financial requirements"
        }
    
    async def _evaluate_technical(
        self,
        technical_facts: Dict[str, Any],
        experience_facts: Dict[str, Any],
        clauses: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Evaluate technical compliance"""
        checks = []
        
        # Get requirements from clauses
        min_experience_years = clauses.get("minimum_experience_years")
        
        # Check experience
        if min_experience_years:
            bidder_experience = experience_facts.get("years_in_business")
            if bidder_experience and bidder_experience >= min_experience_years:
                checks.append({
                    "criterion": "Minimum Experience",
                    "status": "PASS",
                    "reasoning": f"Bidder has {bidder_experience} years experience (minimum: {min_experience_years})",
                    "clause_ids": ["TECH-001"]
                })
            else:
                checks.append({
                    "criterion": "Minimum Experience",
                    "status": "FAIL",
                    "reasoning": f"Bidder has {bidder_experience or 0} years experience (minimum: {min_experience_years})",
                    "clause_ids": ["TECH-001"]
                })
        
        # Check similar projects
        similar_projects = experience_facts.get("similar_projects", [])
        if similar_projects and len(similar_projects) > 0:
            checks.append({
                "criterion": "Similar Work Experience",
                "status": "PASS",
                "reasoning": f"Bidder has completed {len(similar_projects)} similar projects",
                "clause_ids": ["TECH-002"]
            })
        else:
            checks.append({
                "criterion": "Similar Work Experience",
                "status": "FAIL",
                "reasoning": "No similar project experience demonstrated",
                "clause_ids": ["TECH-002"]
            })
        
        # Determine overall technical status
        failed_checks = [c for c in checks if c["status"] == "FAIL"]
        if failed_checks:
            status = "FAIL"
        elif not checks:
            status = "PASS"  # No requirements
        else:
            status = "PASS"
        
        return {
            "status": status,
            "checks": checks,
            "summary": f"{len(checks) - len(failed_checks)}/{len(checks)} technical requirements met" if checks else "No technical requirements"
        }


def get_compliance_agent(db: Session) -> ComplianceAgent:
    """Factory function to get compliance agent"""
    return ComplianceAgent(db)
