"""Test API endpoints to verify data flow"""
from app.database import SessionLocal
from app.models import Tender, TenderComplianceResult
from sqlalchemy.orm import Session

db = SessionLocal()

try:
    # Get all tenders
    tenders = db.query(Tender).all()
    print(f"✅ Found {len(tenders)} tenders in database")
    
    # Get all compliance results
    compliance_results = db.query(TenderComplianceResult).all()
    print(f"✅ Found {len(compliance_results)} compliance results")
    
    # Show which tenders have compliance
    print("\n📊 Tender Compliance Status:")
    for tender in tenders[:5]:  # Show first 5
        compliance = db.query(TenderComplianceResult).filter(
            TenderComplianceResult.tender_id == tender.id
        ).first()
        
        if compliance:
            print(f"   ✅ {tender.title[:50]}... -> {compliance.status}")
        else:
            print(f"   ❌ {tender.title[:50]}... -> NO EVALUATION")
    
    print(f"\n📈 Summary:")
    print(f"   Total Tenders: {len(tenders)}")
    print(f"   Evaluated: {len(compliance_results)}")
    print(f"   Not Evaluated: {len(tenders) - len(compliance_results)}")
    
except Exception as e:
    print(f"❌ Error: {e}")
finally:
    db.close()
