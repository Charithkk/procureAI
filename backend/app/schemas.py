"""Pydantic schemas for API validation"""
from pydantic import BaseModel, Field
from typing import Optional, Dict, Any, List
from datetime import date, datetime
from uuid import UUID


# Tender Schemas

class TenderCreate(BaseModel):
    """Schema for creating a tender"""
    name: str = Field(..., min_length=1, max_length=255)
    description: Optional[str] = None
    tender_date: Optional[date] = None
    clauses: Optional[Dict[str, Any]] = None


class TenderResponse(BaseModel):
    """Schema for tender response"""
    id: UUID
    name: str
    description: Optional[str]
    tender_date: Optional[date]
    status: str
    clauses: Optional[Dict[str, Any]]
    created_at: datetime
    
    class Config:
        from_attributes = True


# Bidder Schemas

class BidderCreate(BaseModel):
    """Schema for creating a bidder"""
    tender_id: UUID
    name: str = Field(..., min_length=1, max_length=255)
    gst: Optional[str] = None
    pan: Optional[str] = None
    cin: Optional[str] = None
    contact_info: Optional[Dict[str, Any]] = None
    bid_price: Optional[float] = None


class BidderResponse(BaseModel):
    """Schema for bidder response"""
    id: UUID
    tender_id: UUID
    name: str
    gst: Optional[str]
    pan: Optional[str]
    cin: Optional[str]
    contact_info: Optional[Dict[str, Any]]
    bid_price: Optional[float]
    created_at: datetime
    
    class Config:
        from_attributes = True


# Fact Schemas

class FactResponse(BaseModel):
    """Schema for extracted facts"""
    id: UUID
    bidder_id: UUID
    financial_facts: Optional[Dict[str, Any]]
    technical_facts: Optional[Dict[str, Any]]
    experience_facts: Optional[Dict[str, Any]]
    
    class Config:
        from_attributes = True


# Compliance Schemas

class ComplianceDetail(BaseModel):
    """Detail of a single compliance check"""
    criterion: str
    status: str  # PASS, FAIL, PARTIAL
    clause_ids: List[str]
    reasoning: str


class ComplianceResponse(BaseModel):
    """Schema for compliance evaluation results"""
    id: UUID
    bidder_id: UUID
    legal_status: str
    financial_status: str
    technical_status: str
    overall_qualified: bool
    details: Optional[Dict[str, Any]]
    
    class Config:
        from_attributes = True


# External Check Schemas

class ExternalCheckResponse(BaseModel):
    """Schema for external verification results"""
    id: UUID
    bidder_id: UUID
    is_active_taxpayer: Optional[bool]
    company_status: Optional[str]
    is_already_blacklisted: bool
    details: Optional[Dict[str, Any]]
    
    class Config:
        from_attributes = True


# Risk Schemas

class RiskFlagResponse(BaseModel):
    """Schema for risk assessment results"""
    id: UUID
    bidder_id: UUID
    risk_score: float
    risk_level: str
    blacklist_candidate: bool
    risk_reasons: Optional[str]
    details: Optional[Dict[str, Any]]
    
    class Config:
        from_attributes = True


# Evaluation Summary

class BidderEvaluation(BaseModel):
    """Complete evaluation for a bidder"""
    bidder: BidderResponse
    facts: Optional[FactResponse]
    compliance: Optional[ComplianceResponse]
    external_check: Optional[ExternalCheckResponse]
    risk: Optional[RiskFlagResponse]
    explanation: Optional[str]  # AI-generated explanation


class EvaluationSummary(BaseModel):
    """Complete evaluation summary for a tender"""
    tender: TenderResponse
    bidders: List[BidderEvaluation]
    generated_at: datetime


# Ingestion Schemas

class IngestionRequest(BaseModel):
    """Request schema for document ingestion"""
    tender_id: Optional[UUID] = None  # None for new tender
    tender_name: Optional[str] = None  # Required if creating new tender
    document_type: str  # "tender" or "bid"


class IngestionResponse(BaseModel):
    """Response schema for document ingestion"""
    success: bool
    message: str
    tender_id: Optional[UUID] = None
    bidder_id: Optional[UUID] = None
    extracted_data: Optional[Dict[str, Any]] = None
