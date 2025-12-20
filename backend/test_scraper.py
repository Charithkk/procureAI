"""Verification script to test Telangana tender scraper"""
import sys
import os
from datetime import datetime

# Add the app directory to the path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from app.services.telangana_scraper import TelanganaTenderScraper

def print_header(text):
    """Print formatted header"""
    print("\n" + "="*60)
    print(f"  {text}")
    print("="*60 + "\n")

def print_success(text):
    """Print success message"""
    print(f"✅ {text}")

def print_error(text):
    """Print error message"""
    print(f"❌ {text}")

def print_info(text):
    """Print info message"""
    print(f"ℹ️  {text}")

def test_scraper():
    """Test the Telangana tender scraper"""
    
    print_header("TELANGANA TENDER SCRAPER VERIFICATION")
    
    # Step 1: Test ChromeDriver
    print_info("Step 1: Testing ChromeDriver installation...")
    try:
        scraper = TelanganaTenderScraper(headless=True)
        scraper.setup_driver()
        print_success("ChromeDriver initialized successfully!")
        scraper.close_driver()
    except Exception as e:
        print_error(f"ChromeDriver failed: {e}")
        print_info("Please install ChromeDriver:")
        print_info("  pip install webdriver-manager")
        return False
    
    # Step 2: Test portal access
    print_info("\nStep 2: Testing portal access...")
    try:
        scraper = TelanganaTenderScraper(headless=True)
        print_info(f"Connecting to: {scraper.TENDER_LIST_URL}")
        
        # Scrape tenders
        start_time = datetime.now()
        tenders = scraper.scrape_tender_list()
        duration = (datetime.now() - start_time).seconds
        
        if len(tenders) == 0:
            print_error("No tenders found!")
            print_info("Possible reasons:")
            print_info("  - Portal structure changed")
            print_info("  - Table ID 'pagetable13' not found")
            print_info("  - Page loading too slow")
            return False
        
        print_success(f"Found {len(tenders)} tenders in {duration} seconds!")
        
        # Step 3: Display sample tenders
        print_header("SAMPLE TENDERS EXTRACTED")
        
        for i, tender in enumerate(tenders[:5], 1):  # Show first 5
            print(f"\n📋 Tender {i}:")
            print(f"   ID: {tender.get('tender_id', 'N/A')}")
            print(f"   Title: {tender.get('title', 'N/A')[:60]}...")
            print(f"   Department: {tender.get('department', 'N/A')}")
            print(f"   Published: {tender.get('publish_date', 'N/A')}")
            print(f"   Closing: {tender.get('close_date', 'N/A')}")
            print(f"   Value: {tender.get('tender_value', 'N/A')}")
            print(f"   Status: {tender.get('status', 'N/A')}")
        
        if len(tenders) > 5:
            print(f"\n... and {len(tenders) - 5} more tenders")
        
        # Step 4: Verify data quality
        print_header("DATA QUALITY CHECK")
        
        valid_count = 0
        for tender in tenders:
            if (tender.get('tender_id') and 
                tender.get('title') and 
                tender.get('department')):
                valid_count += 1
        
        quality_percent = (valid_count / len(tenders)) * 100
        print(f"Valid tenders: {valid_count}/{len(tenders)} ({quality_percent:.1f}%)")
        
        if quality_percent >= 80:
            print_success("Data quality is GOOD!")
        elif quality_percent >= 50:
            print_info("Data quality is ACCEPTABLE")
        else:
            print_error("Data quality is POOR - check scraper selectors")
        
        # Summary
        print_header("VERIFICATION SUMMARY")
        print_success("ChromeDriver: Working")
        print_success(f"Portal Access: Working")
        print_success(f"Tenders Found: {len(tenders)}")
        print_success(f"Data Quality: {quality_percent:.1f}%")
        print_info(f"Scraping Duration: {duration} seconds")
        
        print("\n" + "="*60)
        print("  ✅ SCRAPER IS WORKING!")
        print("="*60 + "\n")
        
        return True
        
    except Exception as e:
        print_error(f"Scraping failed: {e}")
        import traceback
        print("\nFull error:")
        print(traceback.format_exc())
        return False

if __name__ == "__main__":
    success = test_scraper()
    sys.exit(0 if success else 1)
