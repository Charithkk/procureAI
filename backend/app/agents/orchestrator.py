"""Orchestrator - Coordinates all agents for complete evaluation"""
from sqlalchemy.orm import Session
from typing import Dict, Any
from uuid import UUID
import logging

from app.models import Tender
from app.agents.compliance_agent import get_compliance_agent
from app.agents.external_verification_agent import get_external_verification_agent
from app.agents.risk_agent import get_risk_agent
from app.agents.explainability_agent import get_explainability_agent

logger = logging.getLogger(__name__)


class Orchestrator:
    """Orchestrates all evaluation agents"""
    
    def __init__(self, db: Session):
        self.db = db
    
    async def run_complete_evaluation(self, tender_id: UUID) -> Dict[str, Any]:
        """
        Run complete evaluation workflow for a tender
        
        Steps:
        1. Verify tender exists and has bidders
        2. Run Compliance Evaluation Agent
        3. Run External Verification Agent
        4. Run Fraud & Risk Agent
        5. Generate Explainability Summary
        
        Args:
            tender_id: UUID of the tender
        
        Returns:
            Complete evaluation results
        """
        logger.info(f"Starting complete evaluation for tender {tender_id}")
        
        # Step 0: Verify tender exists
        tender = self.db.query(Tender).filter(Tender.id == tender_id).first()
        if not tender:
            raise ValueError("Tender not found")
        
        # Update tender status
        tender.status = "evaluating"
        self.db.commit()
        
        results = {
            "tender_id": str(tender_id),
            "tender_name": tender.name,
            "status": "success",
            "steps": {}
        }
        
        try:
            # Step 1: Compliance Evaluation
            logger.info("Step 1: Running Compliance Evaluation...")
            compliance_agent = get_compliance_agent(self.db)
            compliance_results = await compliance_agent.evaluate_tender_compliance(tender_id)
            results["steps"]["compliance"] = {
                "status": "completed",
                "results": compliance_results
            }
            logger.info(f"Compliance evaluation completed for {len(compliance_results)} bidders")
            
            # Step 2: External Verification
            logger.info("Step 2: Running External Verification...")
            external_agent = get_external_verification_agent(self.db)
            external_results = await external_agent.verify_tender_bidders(tender_id)
            results["steps"]["external_verification"] = {
                "status": "completed",
                "results": external_results
            }
            logger.info(f"External verification completed for {len(external_results)} bidders")
            
            # Step 3: Fraud & Risk Assessment
            logger.info("Step 3: Running Risk Assessment...")
            risk_agent = get_risk_agent(self.db)
            risk_results = await risk_agent.assess_tender_risks(tender_id)
            results["steps"]["risk_assessment"] = {
                "status": "completed",
                "results": risk_results
            }
            logger.info(f"Risk assessment completed for {len(risk_results)} bidders")
            
            # Step 4: Generate Explanations
            logger.info("Step 4: Generating Explanations...")
            explainability_agent = get_explainability_agent(self.db)
            summary = await explainability_agent.generate_evaluation_summary(tender_id)
            results["steps"]["explainability"] = {
                "status": "completed"
            }
            results["summary"] = summary
            logger.info("Explanation generation completed")
            
            # Update tender status to completed
            tender.status = "completed"
            self.db.commit()
            
            logger.info(f"Complete evaluation finished for tender {tender_id}")
            
            return results
            
        except Exception as e:
            logger.error(f"Error during evaluation: {e}")
            tender.status = "error"
            self.db.commit()
            
            results["status"] = "error"
            results["error"] = str(e)
            return results


def get_orchestrator(db: Session) -> Orchestrator:
    """Factory function to get orchestrator"""
    return Orchestrator(db)
