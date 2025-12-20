"""API routes for evaluation endpoints"""
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List, Dict, Any
from uuid import UUID

from app.database import get_db
from app.agents.compliance_agent import get_compliance_agent
from app.agents.external_verification_agent import get_external_verification_agent
from app.agents.risk_agent import get_risk_agent
from app.agents.explainability_agent import get_explainability_agent
from app.agents.orchestrator import get_orchestrator

router = APIRouter(prefix="/api/tenders", tags=["Evaluation"])


@router.post("/{tender_id}/evaluate/compliance")
async def evaluate_compliance(
    tender_id: str,
    db: Session = Depends(get_db)
) -> Dict[str, Any]:
    """
    Run compliance evaluation for all bidders in a tender
    
    Evaluates legal, financial, and technical compliance against tender requirements
    """
    try:
        tender_uuid = UUID(tender_id)
    except ValueError:
        raise HTTPException(status_code=400, detail="Invalid tender_id format")
    
    agent = get_compliance_agent(db)
    results = await agent.evaluate_tender_compliance(tender_uuid)
    
    return {
        "tender_id": tender_id,
        "results": results
    }


@router.post("/{tender_id}/evaluate/external")
async def evaluate_external(
    tender_id: str,
    db: Session = Depends(get_db)
) -> Dict[str, Any]:
    """
    Run external verification for all bidders in a tender
    
    Checks against GST registry, company registry, and blacklist
    """
    try:
        tender_uuid = UUID(tender_id)
    except ValueError:
        raise HTTPException(status_code=400, detail="Invalid tender_id format")
    
    agent = get_external_verification_agent(db)
    results = await agent.verify_tender_bidders(tender_uuid)
    
    return {
        "tender_id": tender_id,
        "results": results
    }


@router.post("/{tender_id}/evaluate/risk")
async def evaluate_risk(
    tender_id: str,
    db: Session = Depends(get_db)
) -> Dict[str, Any]:
    """
    Run fraud and risk assessment for all bidders in a tender
    
    Detects collusion, duplicate contacts, and other fraud indicators
    """
    try:
        tender_uuid = UUID(tender_id)
    except ValueError:
        raise HTTPException(status_code=400, detail="Invalid tender_id format")
    
    agent = get_risk_agent(db)
    results = await agent.assess_tender_risks(tender_uuid)
    
    return {
        "tender_id": tender_id,
        "results": results
    }


@router.get("/{tender_id}/evaluation/summary")
async def get_evaluation_summary(
    tender_id: str,
    db: Session = Depends(get_db)
) -> Dict[str, Any]:
    """
    Get complete evaluation summary with AI-generated explanations
    
    Returns comprehensive evaluation data for all bidders
    """
    try:
        tender_uuid = UUID(tender_id)
    except ValueError:
        raise HTTPException(status_code=400, detail="Invalid tender_id format")
    
    agent = get_explainability_agent(db)
    summary = await agent.generate_evaluation_summary(tender_uuid)
    
    return summary


@router.get("/{tender_id}/evaluation/report")
async def get_evaluation_report(
    tender_id: str,
    db: Session = Depends(get_db)
):
    """
    Generate and download PDF evaluation report
    
    Returns audit-ready PDF report for RTI/CVC purposes
    """
    try:
        tender_uuid = UUID(tender_id)
    except ValueError:
        raise HTTPException(status_code=400, detail="Invalid tender_id format")
    
    from fastapi.responses import Response
    
    agent = get_explainability_agent(db)
    pdf_bytes = await agent.generate_pdf_report(tender_uuid)
    
    return Response(
        content=pdf_bytes,
        media_type="text/html",  # Change to application/pdf when using real PDF generation
        headers={
            "Content-Disposition": f"attachment; filename=evaluation_report_{tender_id}.html"
        }
    )


@router.post("/{tender_id}/run-evaluation")
async def run_complete_evaluation(
    tender_id: str,
    db: Session = Depends(get_db)
) -> Dict[str, Any]:
    """
    **ORCHESTRATOR**: Run complete evaluation workflow
    
    Sequentially executes:
    1. Compliance Evaluation
    2. External Verification
    3. Risk Assessment
    4. Explanation Generation
    
    Returns complete evaluation results
    """
    try:
        tender_uuid = UUID(tender_id)
    except ValueError:
        raise HTTPException(status_code=400, detail="Invalid tender_id format")
    
    orchestrator = get_orchestrator(db)
    results = await orchestrator.run_complete_evaluation(tender_uuid)
    
    return results
