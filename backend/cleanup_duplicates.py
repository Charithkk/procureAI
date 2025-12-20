from sqlalchemy.orm import Session
from app.database import SessionLocal
from app.models import TenderComplianceResult
from sqlalchemy import func

def cleanup_duplicates():
    db = SessionLocal()
    try:
        # Find tender_ids with multiple results
        duplicates = db.query(
            TenderComplianceResult.tender_id, 
            func.count(TenderComplianceResult.id)
        ).group_by(TenderComplianceResult.tender_id).having(func.count(TenderComplianceResult.id) > 1).all()
        
        print(f"Found {len(duplicates)} tenders with duplicate results")
        
        for tender_id, count in duplicates:
            print(f"Cleaning duplicates for {tender_id}...")
            # Get all results for this tender, ordered by created_at desc
            results = db.query(TenderComplianceResult).filter(
                TenderComplianceResult.tender_id == tender_id
            ).order_by(TenderComplianceResult.created_at.desc()).all()
            
            # Keep the first (latest), delete rest
            for res in results[1:]:
                db.delete(res)
            
        db.commit()
        print("Cleanup complete!")
        
    except Exception as e:
        print(f"Error: {e}")
        db.rollback()
    finally:
        db.close()

if __name__ == "__main__":
    cleanup_duplicates()
