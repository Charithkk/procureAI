"""Check database connection and data"""
from app.database import engine
from sqlalchemy import text, inspect

try:
    # Check connection
    inspector = inspect(engine)
    tables = inspector.get_table_names()
    print("✅ Connected to database successfully!")
    print(f"📊 Tables found: {tables}")
    
    # Check compliance results
    with engine.connect() as conn:
        result = conn.execute(text('SELECT COUNT(*) FROM tender_compliance_results'))
        count = result.scalar()
        print(f"\n🔍 Compliance results in DB: {count}")
        
        # Get sample compliance data
        if count > 0:
            result = conn.execute(text('SELECT tender_id, status, created_at FROM tender_compliance_results LIMIT 5'))
            print("\n📝 Sample compliance results:")
            for row in result:
                print(f"   - Tender: {row[0]}, Status: {row[1]}, Created: {row[2]}")
        
        # Check tender count
        result = conn.execute(text('SELECT COUNT(*) FROM tenders'))
        tender_count = result.scalar()
        print(f"\n📋 Total tenders in DB: {tender_count}")
        
    print("\n✅ Database is working correctly!")
    
except Exception as e:
    print(f"❌ Database Error: {e}")
    print("\nTroubleshooting steps:")
    print("1. Make sure PostgreSQL is running")
    print("2. Check your .env file for correct DATABASE_URL")
    print("3. Run: python create_database.py")
