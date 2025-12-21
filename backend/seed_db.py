"""Database seeding script for mock data"""
from sqlalchemy.orm import Session
from app.database import SessionLocal, engine, Base
from app.models import Tender, TenderComplianceResult, Bid
from datetime import date, datetime, timedelta
import logging
import random

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


def seed_bids(db: Session):
    """Seed synthetic bid data for accepted tenders"""
    
    # Get accepted tenders
    accepted_tenders = db.query(Tender).join(TenderComplianceResult).filter(
        TenderComplianceResult.status == "ACCEPT"
    ).limit(5).all()
    
    if not accepted_tenders:
        logger.warning("No accepted tenders found. Skipping bid seeding.")
        return
    
    # Sample bidders with varying profiles
    bidders = [
        {
            "name": "Rajesh Kumar",
            "company": "Kumar Construction Pvt Ltd",
            "email": "rajesh@kumarconstruction.com",
            "phone": "+91-9876543210",
            "gst": "27AABCU9603R1ZM",
            "experience": 12,
            "projects": 25,
            "profile": "Strong technical background with extensive experience in government projects"
        },
        {
            "name": "Priya Sharma",
            "company": "Sharma Builders & Associates",
            "email": "priya@sharmabuilders.com",
            "phone": "+91-9876543211",
            "gst": "29AADCB2230M1ZZ",
            "experience": 8,
            "projects": 15,
            "profile": "Mid-sized firm with focus on quality and timely delivery"
        },
        {
            "name": "Venkat Reddy",
            "company": "Reddy Infra Solutions",
            "email": "venkat@reddyinfra.com",
            "phone": "+91-9876543212",
            "gst": "24AAHCS4750F1Z5",
            "experience": 15,
            "projects": 40,
            "profile": "Large-scale infrastructure specialist with proven track record"
        },
        {
            "name": "Anita Desai",
            "company": "Desai Engineering Works",
            "email": "anita@desaieng.com",
            "phone": "+91-9876543213",
            "gst": "33AAACZ1234Q1ZX",
            "experience": 5,
            "projects": 8,
            "profile": "Newer firm with competitive pricing and innovative approach"
        }
    ]
    
    bid_count = 0
    
    for tender in accepted_tenders:
        # Generate 3-4 bids per tender
        num_bids = random.randint(3, 4)
        selected_bidders = random.sample(bidders, num_bids)
        
        # Base bid amount (extract from tender value or use default)
        try:
            base_amount = 50  # Default 50 lakhs
            if tender.tender_value:
                # Try to extract numeric value
                value_str = tender.tender_value.replace('₹', '').replace(',', '').strip()
                if 'Crore' in value_str:
                    base_amount = float(value_str.replace('Crore', '').strip()) * 100
                elif 'Lakh' in value_str:
                    base_amount = float(value_str.replace('Lakh', '').strip())
        except:
            base_amount = 50
        
        for bidder in selected_bidders:
            # Vary bid amounts (±20% of base)
            variation = random.uniform(0.85, 1.15)
            bid_amount = base_amount * variation
            
            # Generate technical proposal
            technical_proposals = [
                f"We propose a comprehensive {tender.title.lower()} solution with latest technology. Our team has {bidder['experience']} years of experience and has successfully completed {bidder['projects']} similar projects. We will deploy certified engineers and use high-quality materials meeting all IS standards.",
                f"Our approach for {tender.title.lower()} includes detailed planning, quality control, and timely execution. With {bidder['experience']} years in the industry, we have the expertise to deliver exceptional results. Our team will ensure 24/7 supervision and adherence to safety protocols.",
                f"Leveraging our {bidder['experience']} years of experience, we will execute {tender.title.lower()} using proven methodologies. Our {bidder['projects']} completed projects demonstrate our capability. We propose use of advanced equipment and skilled workforce for superior quality delivery.",
                f"{bidder['company']} brings {bidder['experience']} years of specialized experience to {tender.title.lower()}. Our track record of {bidder['projects']} similar projects ensures reliable execution. We will implement best practices and maintain stringent quality standards throughout the project."
            ]
            
            new_bid = Bid(
                tender_id=tender.id,
                bidder_name=bidder['name'],
                bidder_company=bidder['company'],
                bidder_email=bidder['email'],
                bidder_phone=bidder['phone'],
                bidder_gst=bidder['gst'],
                financial_bid=f"₹ {bid_amount:.2f} Lakhs",
                technical_proposal=random.choice(technical_proposals),
                experience_years=bidder['experience'],
                similar_projects=bidder['projects'],
                submitted_at=datetime.utcnow() - timedelta(days=random.randint(1, 10))
            )
            
            db.add(new_bid)
            bid_count += 1
    
    db.commit()
    logger.info(f"Seeded {bid_count} bids for {len(accepted_tenders)} accepted tenders")


def main():
    """Main seeding function"""
    logger.info("Starting database seeding...")
    
    # Create tables
    Base.metadata.create_all(bind=engine)
    
    # Create session
    db = SessionLocal()
    
    try:
        seed_bids(db)
        logger.info("Database seeding completed successfully!")
    except Exception as e:
        logger.error(f"Error during seeding: {e}")
        db.rollback()
        raise
    finally:
        db.close()


if __name__ == "__main__":
    main()
