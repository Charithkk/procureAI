"""Database seeding script for mock data"""
from sqlalchemy.orm import Session
from app.database import SessionLocal, engine, Base
from app.models import GSTRegistry, CompanyRegistry, BlacklistRegistry
from datetime import date
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


def seed_registries(db: Session):
    """Seed mock registry data"""
    
    # Clear existing data
    db.query(GSTRegistry).delete()
    db.query(CompanyRegistry).delete()
    db.query(BlacklistRegistry).delete()
    
    # Seed GST Registry
    gst_entries = [
        GSTRegistry(gst_number="27AABCU9603R1ZM", status="active", company_name="ABC Construction Ltd"),
        GSTRegistry(gst_number="29AADCB2230M1ZZ", status="active", company_name="XYZ Builders Pvt Ltd"),
        GSTRegistry(gst_number="24AAHCS4750F1Z5", status="active", company_name="Prime Contractors"),
        GSTRegistry(gst_number="07AACCP9481D1Z9", status="inactive", company_name="Dodgy Builders"),
        GSTRegistry(gst_number="33AAACZ1234Q1ZX", status="active", company_name="Reliable Infra"),
    ]
    
    for entry in gst_entries:
        db.add(entry)
    
    logger.info(f"Seeded {len(gst_entries)} GST registry entries")
    
    # Seed Company Registry
    company_entries = [
        CompanyRegistry(cin="U45200MH2010PTC204326", status="active", company_name="ABC Construction Ltd"),
        CompanyRegistry(cin="U45400KA2015PTC087562", status="active", company_name="XYZ Builders Pvt Ltd"),
        CompanyRegistry(cin="U45201DL2012PTC234567", status="active", company_name="Prime Contractors"),
        CompanyRegistry(cin="U45202UP2005PTC045678", status="dissolved", company_name="Dodgy Builders"),
        CompanyRegistry(cin="U45203TN2018PTC123456", status="active", company_name="Reliable Infra"),
    ]
    
    for entry in company_entries:
        db.add(entry)
    
    logger.info(f"Seeded {len(company_entries)} company registry entries")
    
    # Seed Blacklist Registry
    blacklist_entries = [
        BlacklistRegistry(
            identifier="07AACCP9481D1Z9",
            identifier_type="gst",
            reason="Previous tender fraud - submitted fake documents",
            blacklisted_date=date(2023, 6, 15)
        ),
        BlacklistRegistry(
            identifier="Dodgy Builders",
            identifier_type="name",
            reason="Collusive bidding in multiple tenders",
            blacklisted_date=date(2023, 8, 20)
        ),
    ]
    
    for entry in blacklist_entries:
        db.add(entry)
    
    logger.info(f"Seeded {len(blacklist_entries)} blacklist entries")
    
    db.commit()
    logger.info("Registry seeding completed successfully")


def main():
    """Main seeding function"""
    logger.info("Starting database seeding...")
    
    # Create tables
    Base.metadata.create_all(bind=engine)
    
    # Create session
    db = SessionLocal()
    
    try:
        seed_registries(db)
        logger.info("Database seeding completed successfully!")
    except Exception as e:
        logger.error(f"Error during seeding: {e}")
        db.rollback()
    finally:
        db.close()


if __name__ == "__main__":
    main()
