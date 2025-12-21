"""
System Test Script
Tests all backend functionality to ensure everything is working correctly
"""
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from sqlalchemy import create_engine, text
from sqlalchemy.orm import sessionmaker
from app.database import Base, get_db
from app.models import Tender, Bid, TenderComplianceResult, ScraperLog
from app.config import settings
import requests
from datetime import datetime

# Colors for output
GREEN = '\033[92m'
RED = '\033[91m'
YELLOW = '\033[93m'
BLUE = '\033[94m'
RESET = '\033[0m'

def print_success(msg):
    print(f"{GREEN}✓ {msg}{RESET}")

def print_error(msg):
    print(f"{RED}✗ {msg}{RESET}")

def print_info(msg):
    print(f"{BLUE}ℹ {msg}{RESET}")

def print_warning(msg):
    print(f"{YELLOW}⚠ {msg}{RESET}")

def print_header(msg):
    print(f"\n{BLUE}{'='*60}")
    print(f"  {msg}")
    print(f"{'='*60}{RESET}\n")

# Create database engine
DATABASE_URL = "postgresql://postgres:password@localhost:5432/procureai"
engine = create_engine(DATABASE_URL)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

def test_database_connection():
    """Test database connection"""
    print_header("Testing Database Connection")
    try:
        db = SessionLocal()
        db.execute(text("SELECT 1"))
        db.close()
        print_success("Database connection successful")
        return True
    except Exception as e:
        print_error(f"Database connection failed: {str(e)}")
        return False

def test_database_tables():
    """Test if all required tables exist"""
    print_header("Testing Database Tables")
    try:
        db = SessionLocal()
        
        # Check each table
        tables = {
            'tenders': Tender,
            'bids': Bid,
            'tender_compliance_results': TenderComplianceResult,
            'scraper_logs': ScraperLog
        }
        
        for table_name, model in tables.items():
            count = db.query(model).count()
            print_success(f"Table '{table_name}' exists - {count} records")
        
        db.close()
        return True
    except Exception as e:
        print_error(f"Table check failed: {str(e)}")
        return False

def test_tender_data():
    """Test tender data and status"""
    print_header("Testing Tender Data")
    try:
        db = SessionLocal()
        
        # Get all tenders
        tenders = db.query(Tender).all()
        print_info(f"Total tenders: {len(tenders)}")
        
        # Get compliance results
        compliance_results = db.query(TenderComplianceResult).all()
        print_info(f"Total compliance results: {len(compliance_results)}")
        
        # Check status distribution
        status_count = {}
        for comp in compliance_results:
            status_count[comp.status] = status_count.get(comp.status, 0) + 1
        
        for status, count in status_count.items():
            print_info(f"  {status}: {count} tenders")
        
        # Check for ACCEPT status tenders
        accepted = db.query(TenderComplianceResult).filter(
            TenderComplianceResult.status == "ACCEPT"
        ).count()
        
        if accepted > 0:
            print_success(f"Found {accepted} accepted tenders (can have bids)")
        else:
            print_warning("No accepted tenders found - View Bids button won't show")
        
        db.close()
        return True
    except Exception as e:
        print_error(f"Tender data check failed: {str(e)}")
        return False

def test_bid_data():
    """Test bid data"""
    print_header("Testing Bid Data")
    try:
        db = SessionLocal()
        
        # Get all bids
        bids = db.query(Bid).all()
        print_info(f"Total bids: {len(bids)}")
        
        # Group by tender
        tender_bids = {}
        for bid in bids:
            tender_bids[bid.tender_id] = tender_bids.get(bid.tender_id, 0) + 1
        
        if tender_bids:
            print_info("Bids per tender:")
            for tender_id, count in tender_bids.items():
                # Get tender title
                tender = db.query(Tender).filter(Tender.id == tender_id).first()
                title = tender.title[:50] + "..." if tender and len(tender.title) > 50 else (tender.title if tender else "Unknown")
                evaluated = db.query(Bid).filter(
                    Bid.tender_id == tender_id,
                    Bid.is_evaluated == "YES"
                ).count()
                print_info(f"  {title}: {count} bids ({evaluated} evaluated)")
        else:
            print_warning("No bids found in database")
        
        db.close()
        return True
    except Exception as e:
        print_error(f"Bid data check failed: {str(e)}")
        return False

def test_backend_server():
    """Test if backend server is running"""
    print_header("Testing Backend Server")
    try:
        response = requests.get("http://localhost:8000/", timeout=5)
        if response.status_code == 200:
            print_success("Backend server is running on http://localhost:8000")
            return True
        else:
            print_warning(f"Backend server responded with status {response.status_code}")
            return False
    except requests.exceptions.ConnectionError:
        print_error("Backend server is not running on http://localhost:8000")
        print_info("Start it with: cd backend && uvicorn app.main:app --reload --port 8000")
        return False
    except Exception as e:
        print_error(f"Server check failed: {str(e)}")
        return False

def test_api_endpoints():
    """Test critical API endpoints"""
    print_header("Testing API Endpoints")
    
    if not test_backend_server():
        print_warning("Skipping endpoint tests - server not running")
        return False
    
    try:
        base_url = "http://localhost:8000"
        
        # Test root endpoint
        response = requests.get(f"{base_url}/")
        if response.status_code == 200:
            print_success("Root endpoint working")
        
        # Test tenders endpoint
        response = requests.get(f"{base_url}/api/tenders/")
        if response.status_code == 200:
            tenders = response.json()
            print_success(f"Tenders endpoint working - {len(tenders)} tenders returned")
        
        # Test API docs
        response = requests.get(f"{base_url}/api/docs")
        if response.status_code == 200:
            print_success("API documentation accessible at http://localhost:8000/api/docs")
        
        return True
    except Exception as e:
        print_error(f"API endpoint test failed: {str(e)}")
        return False

def test_view_bids_availability():
    """Test if View Bids button should appear"""
    print_header("Testing View Bids Button Availability")
    try:
        db = SessionLocal()
        
        # Find tenders with ACCEPT status
        accepted_tenders = db.query(Tender).join(TenderComplianceResult).filter(
            TenderComplianceResult.status == "ACCEPT"
        ).all()
        
        if not accepted_tenders:
            print_warning("No accepted tenders found - View Bids button won't appear")
            print_info("To fix: Evaluate tenders in the dashboard and accept them")
            db.close()
            return False
        
        print_success(f"Found {len(accepted_tenders)} accepted tenders")
        print_info("View Bids button should appear for these tenders:")
        
        for tender in accepted_tenders[:5]:  # Show first 5
            bid_count = db.query(Bid).filter(Bid.tender_id == tender.id).count()
            print_info(f"  • {tender.title[:60]}... ({bid_count} bids)")
        
        if len(accepted_tenders) > 5:
            print_info(f"  ... and {len(accepted_tenders) - 5} more")
        
        db.close()
        return True
    except Exception as e:
        print_error(f"View Bids availability check failed: {str(e)}")
        return False

def main():
    """Run all tests"""
    print(f"\n{BLUE}{'='*60}")
    print(f"  ProcureAI System Test")
    print(f"  {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print(f"{'='*60}{RESET}\n")
    
    results = []
    
    # Run tests
    results.append(("Database Connection", test_database_connection()))
    results.append(("Database Tables", test_database_tables()))
    results.append(("Tender Data", test_tender_data()))
    results.append(("Bid Data", test_bid_data()))
    results.append(("Backend Server", test_backend_server()))
    results.append(("API Endpoints", test_api_endpoints()))
    results.append(("View Bids Availability", test_view_bids_availability()))
    
    # Summary
    print_header("Test Summary")
    passed = sum(1 for _, result in results if result)
    total = len(results)
    
    for test_name, result in results:
        status = f"{GREEN}PASS{RESET}" if result else f"{RED}FAIL{RESET}"
        print(f"  {test_name}: {status}")
    
    print(f"\n{BLUE}{'='*60}{RESET}")
    if passed == total:
        print(f"{GREEN}All tests passed! ({passed}/{total}){RESET}")
    else:
        print(f"{YELLOW}Some tests failed ({passed}/{total} passed){RESET}")
    print(f"{BLUE}{'='*60}{RESET}\n")
    
    return passed == total

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
