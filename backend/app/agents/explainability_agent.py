"""Explainability & Report Agent - Generates audit-ready explanations"""
from sqlalchemy.orm import Session
from typing import Dict, Any, List
from uuid import UUID
from datetime import datetime
import logging

from app.models import Tender, Bidder, Fact, ComplianceResult, ExternalCheckResult, RiskFlag
from app.services.gemini_service import gemini_service
from app.schemas import BidderEvaluation, EvaluationSummary

logger = logging.getLogger(__name__)


class ExplainabilityAgent:
    """Agent responsible for generating explanations and reports"""
    
    def __init__(self, db: Session):
        self.db = db
    
    async def generate_evaluation_summary(
        self,
        tender_id: UUID
    ) -> Dict[str, Any]:
        """
        Generate complete evaluation summary with explanations
        
        Args:
            tender_id: UUID of the tender
        
        Returns:
            Complete evaluation summary with AI explanations
        """
        # Get tender
        tender = self.db.query(Tender).filter(Tender.id == tender_id).first()
        if not tender:
            raise ValueError("Tender not found")
        
        # Get all bidders
        bidders = self.db.query(Bidder).filter(Bidder.tender_id == tender_id).all()
        
        bidder_evaluations = []
        
        for bidder in bidders:
            logger.info(f"Generating explanation for bidder: {bidder.name}")
            evaluation = await self._generate_bidder_evaluation(bidder)
            bidder_evaluations.append(evaluation)
        
        return {
            "tender_id": str(tender.id),
            "tender_name": tender.name,
            "status": tender.status,
            "generated_at": datetime.now().isoformat(),
            "bidders": bidder_evaluations,
            "summary": {
                "total_bidders": len(bidders),
                "qualified_bidders": len([b for b in bidder_evaluations if b.get("overall_qualified")]),
                "high_risk_bidders": len([b for b in bidder_evaluations if b.get("risk", {}).get("risk_level") == "HIGH"]),
                "blacklist_candidates": len([b for b in bidder_evaluations if b.get("risk", {}).get("blacklist_candidate")])
            }
        }
    
    async def _generate_bidder_evaluation(
        self,
        bidder: Bidder
    ) -> Dict[str, Any]:
        """Generate complete evaluation with explanation for a single bidder"""
        
        # Get all evaluation data
        fact = self.db.query(Fact).filter(Fact.bidder_id == bidder.id).first()
        compliance = self.db.query(ComplianceResult).filter(
            ComplianceResult.bidder_id == bidder.id
        ).first()
        external_check = self.db.query(ExternalCheckResult).filter(
            ExternalCheckResult.bidder_id == bidder.id
        ).first()
        risk_flag = self.db.query(RiskFlag).filter(
            RiskFlag.bidder_id == bidder.id
        ).first()
        
        # Prepare data for AI explanation
        bidder_data = {
            "name": bidder.name,
            "gst": bidder.gst,
            "pan": bidder.pan,
            "cin": bidder.cin,
            "bid_price": bidder.bid_price
        }
        
        compliance_data = {
            "legal_status": compliance.legal_status if compliance else "NOT_EVALUATED",
            "financial_status": compliance.financial_status if compliance else "NOT_EVALUATED",
            "technical_status": compliance.technical_status if compliance else "NOT_EVALUATED",
            "overall_qualified": compliance.overall_qualified if compliance else False,
            "details": compliance.details if compliance else {}
        }
        
        risk_data = {
            "risk_score": risk_flag.risk_score if risk_flag else 0.0,
            "risk_level": risk_flag.risk_level if risk_flag else "UNKNOWN",
            "blacklist_candidate": risk_flag.blacklist_candidate if risk_flag else False,
            "risk_reasons": risk_flag.risk_reasons if risk_flag else ""
        }
        
        external_data = {
            "is_active_taxpayer": external_check.is_active_taxpayer if external_check else None,
            "company_status": external_check.company_status if external_check else "unknown",
            "is_already_blacklisted": external_check.is_already_blacklisted if external_check else False
        }
        
        # Generate AI explanation
        explanation = await gemini_service.generate_bidder_explanation(
            bidder_data,
            compliance_data,
            risk_data,
            external_data
        )
        
        # Compile evaluation
        return {
            "bidder_id": str(bidder.id),
            "bidder_name": bidder.name,
            "bidder": {
                "name": bidder.name,
                "gst": bidder.gst,
                "pan": bidder.pan,
                "cin": bidder.cin,
                "bid_price": bidder.bid_price,
                "contact": bidder.contact_info
            },
            "facts": {
                "financial": fact.financial_facts if fact else {},
                "technical": fact.technical_facts if fact else {},
                "experience": fact.experience_facts if fact else {}
            } if fact else None,
            "compliance": compliance_data,
            "external_check": external_data,
            "risk": risk_data,
            "overall_qualified": compliance.overall_qualified if compliance else False,
            "explanation": explanation
        }
    
    async def generate_pdf_report(
        self,
        tender_id: UUID
    ) -> bytes:
        """
        Generate PDF report for RTI/audit purposes
        
        Args:
            tender_id: UUID of the tender
        
        Returns:
            PDF bytes
        """
        # Get evaluation summary
        summary = await self.generate_evaluation_summary(tender_id)
        
        # Generate HTML report
        html = self._generate_html_report(summary)
        
        # Convert to PDF (simplified - using basic HTML)
        # In production, use WeasyPrint or ReportLab for professional PDF
        logger.info("PDF generation would happen here")
        
        return html.encode('utf-8')
    
    def _generate_html_report(self, summary: Dict[str, Any]) -> str:
        """Generate HTML report from evaluation summary"""
        html = f"""
<!DOCTYPE html>
<html>
<head>
    <title>Tender Evaluation Report - {summary['tender_name']}</title>
    <style>
        body {{ font-family: Arial, sans-serif; margin: 40px; }}
        h1 {{ color: #2c3e50; }}
        h2 {{ color: #34495e; border-bottom: 2px solid #3498db; padding-bottom: 10px; }}
        .bidder {{ margin: 20px 0; padding: 15px; border: 1px solid #ddd; }}
        .pass {{ color: green; }}
        .fail {{ color: red; }}
        .risk-high {{ color: red; font-weight: bold; }}
        .risk-medium {{ color: orange; font-weight: bold; }}
        .risk-low {{ color: green; }}
        table {{ border-collapse: collapse; width: 100%; margin: 10px 0; }}
        th, td {{ border: 1px solid #ddd; padding: 8px; text-align: left; }}
        th {{ background-color: #3498db; color: white; }}
    </style>
</head>
<body>
    <h1>Tender Evaluation Report</h1>
    <p><strong>Tender:</strong> {summary['tender_name']}</p>
    <p><strong>Generated:</strong> {summary['generated_at']}</p>
    
    <h2>Summary</h2>
    <table>
        <tr><th>Metric</th><th>Count</th></tr>
        <tr><td>Total Bidders</td><td>{summary['summary']['total_bidders']}</td></tr>
        <tr><td>Qualified Bidders</td><td>{summary['summary']['qualified_bidders']}</td></tr>
        <tr><td>High Risk Bidders</td><td>{summary['summary']['high_risk_bidders']}</td></tr>
        <tr><td>Blacklist Candidates</td><td>{summary['summary']['blacklist_candidates']}</td></tr>
    </table>
    
    <h2>Bidder Evaluations</h2>
"""
        
        for bidder_eval in summary['bidders']:
            qualified_class = 'pass' if bidder_eval['overall_qualified'] else 'fail'
            qualified_text = 'QUALIFIED' if bidder_eval['overall_qualified'] else 'NOT QUALIFIED'
            
            risk_class = f"risk-{bidder_eval['risk']['risk_level'].lower()}"
            
            html += f"""
    <div class="bidder">
        <h3>{bidder_eval['bidder_name']} - <span class="{qualified_class}">{qualified_text}</span></h3>
        <p><strong>Bid Price:</strong> ₹{bidder_eval['bidder']['bid_price'] or 'N/A'}</p>
        
        <h4>Compliance Status</h4>
        <ul>
            <li>Legal: {bidder_eval['compliance']['legal_status']}</li>
            <li>Financial: {bidder_eval['compliance']['financial_status']}</li>
            <li>Technical: {bidder_eval['compliance']['technical_status']}</li>
        </ul>
        
        <h4>Risk Assessment</h4>
        <p class="{risk_class}">Risk Level: {bidder_eval['risk']['risk_level']} (Score: {bidder_eval['risk']['risk_score']:.2f})</p>
        <p><strong>Blacklist Candidate:</strong> {'YES' if bidder_eval['risk']['blacklist_candidate'] else 'NO'}</p>
        
        <h4>Explanation</h4>
        <p>{bidder_eval['explanation']}</p>
    </div>
"""
        
        html += """
</body>
</html>
"""
        return html


def get_explainability_agent(db: Session) -> ExplainabilityAgent:
    """Factory function to get explainability agent"""
    return ExplainabilityAgent(db)
