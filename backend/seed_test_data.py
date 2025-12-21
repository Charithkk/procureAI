"""Create test tenders and bids for demonstration"""
from app.database import SessionLocal
from app.models import Tender, TenderComplianceResult, Bid
from datetime import datetime, timedelta
import uuid
import random

db = SessionLocal()

# Delete existing test data first
print("Cleaning up existing test data...")
existing_test_tenders = db.query(Tender).filter(
    Tender.tender_id.like('TEST_%')
).all()

for tender in existing_test_tenders:
    # Delete related compliance results
    db.query(TenderComplianceResult).filter(
        TenderComplianceResult.tender_id == tender.id
    ).delete()
    
    # Delete related bids
    db.query(Bid).filter(
        Bid.tender_id == tender.id
    ).delete()
    
    # Delete tender
    db.delete(tender)

db.commit()
print(f"✓ Cleaned up {len(existing_test_tenders)} existing test tenders")

# Clear existing bids and create test tenders
print("\nCreating test tenders with ACCEPT status...")

# Create 3 accepted tenders
test_tenders = [
    {
        "tender_id": "TEST_RB_001",
        "title": "Construction of NH-44 Highway Expansion Project",
        "department": "R&B - TELANGANA",
        "tender_value": "₹ 45 Crores",
        "risk_score": 22
    },
    {
        "tender_id": "TEST_PRED_002",
        "title": "Road Strengthening and Maintenance in Hyderabad Circle",
        "department": "PRED - TELANGANA",
        "tender_value": "₹ 28 Crores",
        "risk_score": 25
    },
    {
        "tender_id": "TEST_GHMC_003",
        "title": "Urban Infrastructure Development - Phase 2",
        "department": "GHMC",
        "tender_value": "₹ 65 Crores",
        "risk_score": 28
    }
]

tender_ids = []

for tender_data in test_tenders:
    # Create tender
    tender = Tender(
        id=str(uuid.uuid4()),
        tender_id=tender_data["tender_id"],
        title=tender_data["title"],
        department=tender_data["department"],
        tender_value=tender_data["tender_value"],
        status='OPEN',
        publish_date=datetime.utcnow() - timedelta(days=15),
        close_date=datetime.utcnow() + timedelta(days=30)
    )
    db.add(tender)
    db.flush()
    
    # Create compliance result as ACCEPTED
    compliance = TenderComplianceResult(
        tender_id=tender.id,
        status='ACCEPT',
        reasoning=f'Test tender for {tender_data["department"]} - meets all compliance requirements',
        risk_score=tender_data["risk_score"]
    )
    db.add(compliance)
    
    tender_ids.append(tender.id)
    print(f"✓ Created tender: {tender.tender_id} - {tender.title}")

db.commit()

# Now create bids for each tender
print("\nCreating test bids...")

bidders = [
    {
        "name": "Rajesh Kumar",
        "company": "Kumar Construction Pvt Ltd",
        "email": "rajesh@kumarconstruction.com",
        "phone": "+91-9876543210",
        "gst": "27AABCU9603R1ZM",
        "experience": 12,
        "projects": 25,
    },
    {
        "name": "Priya Sharma",
        "company": "Sharma Builders & Associates",
        "email": "priya@sharmabuilders.com",
        "phone": "+91-9876543211",
        "gst": "29AADCB2230M1ZZ",
        "experience": 8,
        "projects": 15,
    },
    {
        "name": "Venkat Reddy",
        "company": "Reddy Infra Solutions",
        "email": "venkat@reddyinfra.com",
        "phone": "+91-9876543212",
        "gst": "24AAHCS4750F1Z5",
        "experience": 15,
        "projects": 40,
    },
    {
        "name": "Anita Desai",
        "company": "Desai Engineering Works",
        "email": "anita@desaieng.com",
        "phone": "+91-9876543213",
        "gst": "33AAACZ1234Q1ZX",
        "experience": 5,
        "projects": 8,
    }
]

technical_proposals = [
    "We propose a comprehensive construction solution with latest technology and equipment. Our experienced team will ensure quality delivery within timeline. We follow ISO standards and safety protocols.",
    "Our approach includes detailed project planning, quality control, and risk management. With proven track record in government projects, we guarantee timely completion with superior quality.",
    "Leveraging our extensive experience, we will deploy certified engineers and use high-quality materials meeting all IS standards. Our methodology ensures cost-effective and efficient execution.",
    "We bring specialized expertise in infrastructure projects. Our team will implement best practices, maintain stringent quality standards, and ensure 24/7 project supervision."
]

bid_count = 0
for tender_id in tender_ids:
    tender = db.query(Tender).filter(Tender.id == tender_id).first()
    
    # Create 3-4 bids per tender
    num_bids = random.randint(3, 4)
    selected_bidders = random.sample(bidders, num_bids)
    
    # Extract base amount from tender value
    base_amount = 50  # Default
    if tender.tender_value and 'Crore' in tender.tender_value:
        try:
            base_amount = float(tender.tender_value.replace('₹', '').replace('Crores', '').replace(',', '').strip()) * 100
        except:
            pass
    
    for bidder in selected_bidders:
        # Vary bid amounts (85% to 115% of base)
        variation = random.uniform(0.85, 1.15)
        bid_amount = base_amount * variation
        
        bid = Bid(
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
        db.add(bid)
        bid_count += 1

db.commit()

print(f"\n✓ Created {bid_count} bids for {len(tender_ids)} tenders")
print("\n🎉 Test data creation completed successfully!")
print("\nNext steps:")
print("1. Start backend: .\\start.ps1")
print("2. Open browser and go to Evaluated Tenders page")
print("3. Click 'View Bids' on any accepted tender")
print("4. Click 'Evaluate with AI' to trigger scoring")

db.close()
