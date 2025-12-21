"""Database models for Telangana eProcurement tender scraper"""
from sqlalchemy import Column, String, DateTime, Text, ForeignKey, Integer
from sqlalchemy.orm import relationship
from app.database import Base
from datetime import datetime
import uuid

class Tender(Base):
    """Tender information from Telangana eProcurement portal"""
    __tablename__ = "tenders"
    
    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    tender_id = Column(String(100), unique=True, nullable=False, index=True)  # Official tender ID
    title = Column(Text, nullable=False)
    department = Column(String(500))
    organization = Column(String(500))
    publish_date = Column(DateTime)
    close_date = Column(DateTime)
    status = Column(String(50), default='OPEN')  # OPEN, CLOSED, CANCELLED
    detail_url = Column(Text)  # URL to tender detail page
    tender_value = Column(String(100))  # Estimated value if available
    location = Column(String(200))
    
    # Metadata
    created_at = Column(DateTime, default=datetime.utcnow)
    last_updated = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    last_scraped = Column(DateTime, default=datetime.utcnow)
    
    # Relationships
    documents = relationship("TenderDocument", back_populates="tender", cascade="all, delete-orphan")


class TenderDocument(Base):
    """Documents associated with tenders"""
    __tablename__ = "tender_documents"
    
    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    tender_id = Column(String(36), ForeignKey('tenders.id', ondelete='CASCADE'), nullable=False)
    
    document_name = Column(String(500), nullable=False)
    document_url = Column(Text, nullable=False)
    document_type = Column(String(100))  # NIT, Corrigendum, Amendment, BOQ, etc.
    file_size = Column(String(50))
    
    created_at = Column(DateTime, default=datetime.utcnow)
    
    # Relationships
    tender = relationship("Tender", back_populates="documents")


class ScraperLog(Base):
    """Log of scraper runs"""
    __tablename__ = "scraper_logs"
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    scrape_time = Column(DateTime, default=datetime.utcnow)
    status = Column(String(50))  # SUCCESS, FAILED, PARTIAL
    tenders_found = Column(Integer, default=0)
    tenders_added = Column(Integer, default=0)
    tenders_updated = Column(Integer, default=0)
    tenders_closed = Column(Integer, default=0)
    error_message = Column(Text)
    duration_seconds = Column(Integer)


class TenderComplianceResult(Base):
    """Compliance result for a tender against internal policies"""
    __tablename__ = "tender_compliance_results"
    
    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    tender_id = Column(String(36), ForeignKey('tenders.id', ondelete='CASCADE'), unique=True, nullable=False)
    
    status = Column(String(50))  # ACCEPT, REJECT, NEEDS_REVIEW
    reasoning = Column(Text)  # Detailed explanation
    matched_policies = Column(Text)  # JSON or list of matched policy IDs
    risk_score = Column(Integer, default=0)  # 0-100
    
    created_at = Column(DateTime, default=datetime.utcnow)
    
    # Relationship
    tender = relationship("Tender", back_populates="compliance_result")


class Bid(Base):
    """Bid submitted for a tender"""
    __tablename__ = "bids"
    
    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    tender_id = Column(String(36), ForeignKey('tenders.id', ondelete='CASCADE'), nullable=False)
    
    # Bidder Information
    bidder_name = Column(String(500), nullable=False)
    bidder_company = Column(String(500), nullable=False)
    bidder_email = Column(String(255))
    bidder_phone = Column(String(50))
    bidder_gst = Column(String(50))
    
    # Bid Details
    financial_bid = Column(String(100))  # Quoted amount
    technical_proposal = Column(Text)  # Summary of technical proposal
    experience_years = Column(Integer, default=0)
    similar_projects = Column(Integer, default=0)
    
    # Scoring (populated after evaluation)
    financial_score = Column(Integer, default=0)  # 0-100
    technical_score = Column(Integer, default=0)  # 0-100
    overall_score = Column(Integer, default=0)  # 0-100
    rank = Column(Integer)  # Rank among all bids for this tender
    
    # Evaluation Details
    is_evaluated = Column(String(10), default='NO')  # YES/NO
    scoring_details = Column(Text)  # JSON with detailed scoring breakdown
    recommendation = Column(Text)  # AI recommendation
    
    # Metadata
    submitted_at = Column(DateTime, default=datetime.utcnow)
    evaluated_at = Column(DateTime)
    
    # Relationship
    tender = relationship("Tender", back_populates="bids")


# Update Tender class to include relationships
Tender.compliance_result = relationship("TenderComplianceResult", uselist=False, back_populates="tender", cascade="all, delete-orphan")
Tender.bids = relationship("Bid", back_populates="tender", cascade="all, delete-orphan")
