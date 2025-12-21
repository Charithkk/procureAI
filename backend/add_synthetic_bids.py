"""Add synthetic bid data for specific tenders"""
from app.database import SessionLocal
from app.models import Tender, Bid
from datetime import datetime, timedelta
import random

db = SessionLocal()

try:
    # Find the two tenders by title
    tender1 = db.query(Tender).filter(
        Tender.title.contains("Medak Circle")
    ).first()
    
    tender2 = db.query(Tender).filter(
        Tender.title.contains("Karimnagar Circle")
    ).first()
    
    if not tender1:
        print("❌ Tender 1 (Medak Circle) not found")
    else:
        print(f"✅ Found Tender 1: {tender1.title[:60]}...")
    
    if not tender2:
        print("❌ Tender 2 (Karimnagar Circle) not found")
    else:
        print(f"✅ Found Tender 2: {tender2.title[:60]}...")
    
    if not tender1 and not tender2:
        print("\n❌ No tenders found. Exiting.")
        exit(1)
    
    # Synthetic bid data templates
    companies = [
        {
            "name": "L&T Construction",
            "company": "Larsen & Toubro Ltd",
            "email": "bids@lntecc.com",
            "phone": "+91-40-2345-6789",
            "gst": "36AAACL0379B1Z5",
            "experience": 18,
            "similar_projects": 24
        },
        {
            "name": "NCC Limited",
            "company": "Nagarjuna Construction Company Ltd",
            "email": "tenders@ncclimited.com",
            "phone": "+91-40-2344-5566",
            "gst": "36AAACP7735A1ZD",
            "experience": 15,
            "similar_projects": 20
        },
        {
            "name": "Megha Engineering",
            "company": "Megha Engineering & Infrastructures Ltd",
            "email": "contracts@meicon.in",
            "phone": "+91-40-2333-4444",
            "gst": "36AAACM5482E1Z9",
            "experience": 12,
            "similar_projects": 16
        },
        {
            "name": "Patel Infrastructure",
            "company": "Patel Infrastructure Pvt Ltd",
            "email": "bids@patelinfra.in",
            "phone": "+91-40-2322-3344",
            "gst": "36AABCP1234K1Z2",
            "experience": 10,
            "similar_projects": 12
        },
        {
            "name": "Gayatri Projects",
            "company": "Gayatri Projects Limited",
            "email": "tenders@gayatri.co.in",
            "phone": "+91-40-2311-2233",
            "gst": "36AAACG2468D1ZA",
            "experience": 14,
            "similar_projects": 18
        },
        {
            "name": "Sadbhav Engineering",
            "company": "Sadbhav Engineering Ltd",
            "email": "contracts@sadbhav.co.in",
            "phone": "+91-40-2300-1122",
            "gst": "36AAACS5791F1Z3",
            "experience": 11,
            "similar_projects": 14
        },
        {
            "name": "APCO Infratech",
            "company": "APCO Infratech Pvt Ltd",
            "email": "bids@apcoinfra.com",
            "phone": "+91-40-2399-8877",
            "gst": "36AABCA9876M1Z7",
            "experience": 8,
            "similar_projects": 10
        },
        {
            "name": "Dilip Buildcon",
            "company": "Dilip Buildcon Ltd",
            "email": "tenders@dilipbuildcon.com",
            "phone": "+91-40-2388-7766",
            "gst": "36AAACD3579N1Z1",
            "experience": 13,
            "similar_projects": 17
        }
    ]
    
    def create_bids_for_tender(tender, base_amount, count=7):
        """Create synthetic bids for a tender"""
        print(f"\n📝 Creating {count} bids for tender: {tender.title[:60]}...")
        
        # Clear existing bids
        existing = db.query(Bid).filter(Bid.tender_id == tender.id).all()
        for bid in existing:
            db.delete(bid)
        print(f"   Cleared {len(existing)} existing bids")
        
        # Shuffle companies for variety
        selected_companies = random.sample(companies, min(count, len(companies)))
        
        for i, company in enumerate(selected_companies):
            # Vary financial bid by ±15%
            financial_bid = base_amount * random.uniform(0.85, 1.15)
            
            bid = Bid(
                tender_id=tender.id,
                bidder_name=company["name"],
                bidder_company=company["company"],
                bidder_email=company["email"],
                bidder_phone=company["phone"],
                bidder_gst=company["gst"],
                financial_bid=f"₹{financial_bid:.2f} Cr",
                technical_proposal=f"Proposed {random.randint(18, 30)} month completion timeline with {random.randint(200, 400)} workforce. Equipment: {random.randint(15, 35)} heavy machinery units including excavators, graders, and pavers.",
                experience_years=company["experience"],
                similar_projects=company["similar_projects"],
                # NOT EVALUATED YET
                is_evaluated='NO',
                financial_score=0,
                technical_score=0,
                overall_score=0,
                rank=None,
                scoring_details=None,
                recommendation=None,
                submitted_at=datetime.utcnow() - timedelta(days=random.randint(1, 15)),
                evaluated_at=None
            )
            db.add(bid)
            print(f"   ✅ Added bid from {company['company']}: {bid.financial_bid}")
        
        db.commit()
        print(f"   ✅ Successfully added {count} bids (all unevaluated)")
    
    # Add bids for both tenders
    if tender1:
        create_bids_for_tender(tender1, base_amount=65.5, count=7)  # ₹65.5 Cr base
    
    if tender2:
        create_bids_for_tender(tender2, base_amount=58.3, count=7)  # ₹58.3 Cr base
    
    print("\n" + "="*60)
    print("✅ Synthetic bid data added successfully!")
    print("="*60)
    print("\n📌 Next steps:")
    print("   1. Go to the tender detail page")
    print("   2. Click 'View Bids' button")
    print("   3. Click 'Evaluate Bids' to run AI evaluation")
    print("   4. Watch the workflow and see rankings!")
    
except Exception as e:
    print(f"❌ Error: {e}")
    db.rollback()
finally:
    db.close()
