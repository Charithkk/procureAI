"""Reset database tables with CASCADE"""
from sqlalchemy import text
from app.database import engine, Base, SessionLocal
from app.models import Tender, TenderDocument, ScraperLog

# Get a database session
db = SessionLocal()

try:
    print("Dropping all tables with CASCADE...")
    
    # Drop tables manually with CASCADE
    with engine.connect() as conn:
        conn.execute(text("DROP TABLE IF EXISTS tender_documents CASCADE"))
        conn.execute(text("DROP TABLE IF EXISTS tenders CASCADE"))
        conn.execute(text("DROP TABLE IF EXISTS scraper_logs CASCADE"))
        conn.commit()
    
    print("✅ Tables dropped")
    
    # Create all tables
    print("Creating tables...")
    Base.metadata.create_all(bind=engine)
    print("✅ Tables created successfully!")
    print("\nYou can now start the server with: python -m app.main")
    
except Exception as e:
    print(f"❌ Error: {e}")
finally:
    db.close()
