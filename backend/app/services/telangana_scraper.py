"""Telangana eProcurement portal scraper using Selenium"""
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.chrome.service import Service
from selenium.common.exceptions import TimeoutException, NoSuchElementException
from webdriver_manager.chrome import ChromeDriverManager
from datetime import datetime, timedelta
import logging
import time
from typing import List, Dict
import re

logger = logging.getLogger(__name__)

class TelanganaTenderScraper:
    """Scraper for Telangana eProcurement portal"""
    
    BASE_URL = "https://tender.telangana.gov.in/"
    TENDER_LIST_URL = "https://tender.telangana.gov.in/TenderDetailsHome.html"
    
    def __init__(self, headless: bool = True):
        """Initialize scraper with Chrome options"""
        self.headless = headless
        self.driver = None
        
    def setup_driver(self):
        """
        Initialize Selenium WebDriver with automatic ChromeDriver management or system driver
        """
        try:
            from selenium.webdriver.chrome.service import Service
            from webdriver_manager.chrome import ChromeDriverManager
            from webdriver_manager.core.os_manager import ChromeType
            import os
            
            # Chrome options
            chrome_options = Options()
            
            # Use system Chromium if specified (Docker environment)
            if os.environ.get("CHROME_BIN"):
                chrome_options.binary_location = os.environ.get("CHROME_BIN")
            
            if self.headless:
                chrome_options.add_argument('--headless=new')
            
            chrome_options.add_argument('--no-sandbox')
            chrome_options.add_argument('--disable-dev-shm-usage')
            chrome_options.add_argument('--disable-gpu')
            chrome_options.add_argument('--window-size=1920,1080')
            chrome_options.add_argument('--user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36')
            
            # Suppress GCM and logging noise
            chrome_options.add_argument("--disable-notifications")
            chrome_options.add_argument("--disable-sync")
            chrome_options.add_argument("--disable-background-networking")
            chrome_options.add_experimental_option('excludeSwitches', ['enable-logging'])
            
            # check for system installed driver first (Docker environment)
            system_driver_path = os.environ.get("CHROMEDRIVER_PATH")
            if system_driver_path and os.path.exists(system_driver_path):
                logger.info(f"Using system ChromeDriver at {system_driver_path}")
                try:
                    service = Service(executable_path=system_driver_path)
                    self.driver = webdriver.Chrome(service=service, options=chrome_options)
                    self.driver.implicitly_wait(10)
                    logger.info("Chrome WebDriver initialized successfully (System)")
                    return
                except Exception as e_sys:
                    logger.warning(f"System driver failed: {e_sys}, falling back to auto-detect...")

            # Try to initialize ChromeDriver with better compatibility
            try:
                # OPTIMIZATION: Try specific version matching the installed Chrome 143
                try:
                    logger.info("Attempting to use specific ChromeDriver version 143...")
                    service = Service(ChromeDriverManager(version="143.0.7499.109").install())
                    self.driver = webdriver.Chrome(service=service, options=chrome_options)
                except Exception as e_ver:
                    logger.warning(f"Specific version 143 failed: {e_ver}, falling back to auto-detect...")
                    
                    # First fallback: Use webdriver-manager with Chromium
                    service = Service(ChromeDriverManager(chrome_type=ChromeType.CHROMIUM).install())
                    self.driver = webdriver.Chrome(service=service, options=chrome_options)
            except Exception as e1:
                logger.warning(f"Chromium driver failed: {e1}, trying regular Chrome...")
                try:
                    # Second fallback: Use regular Chrome auto-detect
                    service = Service(ChromeDriverManager().install())
                    self.driver = webdriver.Chrome(service=service, options=chrome_options)
                except Exception as e2:
                    logger.error(f"Regular Chrome failed: {e2}, trying without service...")
                    # Third attempt: Without service (use system ChromeDriver)
                    self.driver = webdriver.Chrome(options=chrome_options)
            
            self.driver.implicitly_wait(10)
            logger.info("Chrome WebDriver initialized successfully")
            
        except Exception as e:
            logger.error(f"Failed to initialize Chrome WebDriver: {e}")
            raise Exception(f"ChromeDriver initialization failed. Please ensure Chrome browser is installed.")
    
    def close_driver(self):
        """Close the WebDriver"""
        if self.driver:
            self.driver.quit()
            logger.info("Chrome WebDriver closed")
    
    def scrape_tender_list(self) -> List[Dict]:
        """
        Scrape the tender listing page
        
        Returns:
            List of tender dictionaries with basic information
        """
        try:
            self.setup_driver()
            tenders = []
            
            logger.info(f"Accessing base URL: {self.BASE_URL}")
            self.driver.get(self.BASE_URL)
            
            # Wait for page to load
            time.sleep(5)
            logger.info(f"Current page title: {self.driver.title}")
            
            # Try to click "More..." link to get to tender list
            try:
                # Look for "More..." link
                more_links = self.driver.find_elements(By.PARTIAL_LINK_TEXT, "More...")
                if more_links:
                    logger.info("Found 'More...' link, clicking...")
                    more_links[0].click()
                    time.sleep(5)
                else:
                    logger.warning("'More...' link not found, checking if table is already present...")
            except Exception as e:
                logger.warning(f"Error clicking 'More...' link: {e}")
            
            # Wait for tender table to be present (table ID is pagetable13)
            try:
                WebDriverWait(self.driver, 30).until(
                    EC.presence_of_element_located((By.CSS_SELECTOR, "table#pagetable13"))
                )
                logger.info("Tender table found")
            except TimeoutException:
                logger.warning("Tender table not found with ID pagetable13")
                
                # Debug: Print page source or other tables
                tables = self.driver.find_elements(By.TAG_NAME, "table")
                logger.info(f"debug: Found {len(tables)} tables on page")
                for t in tables:
                    logger.info(f"Table ID: {t.get_attribute('id')}")
                
                return []
            
            # Find tender rows in the table
            tender_rows = self.driver.find_elements(By.CSS_SELECTOR, "table#pagetable13 tbody tr")
            logger.info(f"Found {len(tender_rows)} tender rows")
            
            for row in tender_rows:
                try:
                    tender_data = self.extract_tender_from_row(row)
                    if tender_data:
                        tenders.append(tender_data)
                except Exception as e:
                    logger.error(f"Error extracting tender from row: {e}")
                    continue
            
            return tenders
            
        except Exception as e:
            logger.error(f"Error scraping tender list: {e}")
            return []
        finally:
            self.close_driver()
    
    def extract_tender_from_row(self, row) -> Dict:
        """
        Extract tender information from a table row
        
        Table structure (TD columns):
        0: Department Name
        1: Tender ID
        2: Enquiry/IFB/Tender Notice Number
        3: Tender Category
        4: Name of Work
        5: Estimated Contract Value
        6: Published Date & Time
        7: Bid Submission Start Date & Time
        8: Bid Submission Closing Date & Time
        9: Action (links)
        """
        try:
            cells = row.find_elements(By.TAG_NAME, "td")
            
            if len(cells) < 9:
                return None
            
            # Extract data from cells based on actual table structure
            tender_data = {
                'tender_id': cells[1].text.strip(),  # Tender ID (column 1)
                'title': cells[4].text.strip(),  # Name of Work (column 4)
                'department': cells[0].text.strip(),  # Department Name (column 0)
                'publish_date': self.parse_date(cells[6].text.strip()),  # Published Date (column 6)
                'close_date': self.parse_date(cells[8].text.strip()),  # Closing Date (column 8)
                'tender_value': cells[5].text.strip(),  # Estimated Value (column 5)
                'status': 'OPEN',  # Default to OPEN; will be updated if past closing date
            }
            
            # Try to get detail URL from Action column (column 9)
            try:
                action_cell = cells[9]
                # Look for links in the action cell
                links = action_cell.find_elements(By.TAG_NAME, "a")
                if links:
                    # Get the first link's onclick attribute or href
                    first_link = links[0]
                    onclick = first_link.get_attribute("onclick")
                    if onclick:
                        # Extract tender reference from onclick if possible
                        # For now, just mark that we have an action
                        tender_data['detail_url'] = self.BASE_URL  # Base URL for now
                    else:
                        href = first_link.get_attribute("href")
                        if href:
                            tender_data['detail_url'] = href
            except Exception as e:
                logger.debug(f"Could not extract detail URL: {e}")
                tender_data['detail_url'] = ''
            
            return tender_data if tender_data['tender_id'] else None
            
        except Exception as e:
            logger.error(f"Error extracting tender data: {e}")
            return None
    
    def scrape_tender_details(self, detail_url: str) -> Dict:
        """
        Scrape detailed information from tender detail page
        
        Args:
            detail_url: URL of tender detail page
            
        Returns:
            Dictionary with detailed tender info and documents
        """
        try:
            self.setup_driver()
            
            logger.info(f"Scraping tender details from: {detail_url}")
            self.driver.get(detail_url)
            time.sleep(3)
            
            details = {
                'documents': [],
                'organization': '',
                'tender_value': '',
                'location': ''
            }
            
            # Extract documents
            try:
                doc_links = self.driver.find_elements(By.CSS_SELECTOR, "a[href$='.pdf'], a[href$='.PDF']")
                
                for link in doc_links:
                    doc_name = link.text.strip()
                    doc_url = link.get_attribute("href")
                    
                    # Determine document type
                    doc_type = self.classify_document(doc_name)
                    
                    if doc_name and doc_url:
                        details['documents'].append({
                            'document_name': doc_name,
                            'document_url': doc_url,
                            'document_type': doc_type
                        })
                
                logger.info(f"Found {len(details['documents'])} documents")
                
            except Exception as e:
                logger.error(f"Error extracting documents: {e}")
            
            return details
            
        except Exception as e:
            logger.error(f"Error scraping tender details: {e}")
            return {'documents': []}
        finally:
            self.close_driver()
    
    def parse_date(self, date_str: str) -> datetime:
        """Parse date string to datetime object"""
        if not date_str:
            return None
        
        # Try common date formats
        formats = [
            '%d/%m/%Y %I:%M %p',  # 28/11/2025 02:05 PM
            '%d-%m-%Y %I:%M %p',
            '%d-%m-%Y',
            '%d/%m/%Y',
            '%Y-%m-%d',
            '%d-%b-%Y',
            '%d %b %Y',
        ]
        
        for fmt in formats:
            try:
                return datetime.strptime(date_str.strip(), fmt)
            except ValueError:
                continue
        
        logger.warning(f"Could not parse date: {date_str}")
        return None
    
    def determine_status(self, status_text: str) -> str:
        """Determine tender status from text"""
        status_text = status_text.lower()
        
        if 'open' in status_text or 'active' in status_text:
            return 'OPEN'
        elif 'closed' in status_text or 'expired' in status_text:
            return 'CLOSED'
        elif 'cancel' in status_text:
            return 'CANCELLED'
        else:
            return 'OPEN'
    
    def classify_document(self, doc_name: str) -> str:
        """Classify document type from name"""
        doc_name_lower = doc_name.lower()
        
        if 'nit' in doc_name_lower or 'notice' in doc_name_lower:
            return 'NIT'
        elif 'corrigen' in doc_name_lower or 'addend' in doc_name_lower:
            return 'Corrigendum'
        elif 'amendment' in doc_name_lower:
            return 'Amendment'
        elif 'boq' in doc_name_lower or 'bill' in doc_name_lower:
            return 'BOQ'
        elif 'technical' in doc_name_lower:
            return 'Technical Specification'
        else:
            return 'Other'


# Global scraper instance
scraper = TelanganaTenderScraper(headless=True)

def get_scraper() -> TelanganaTenderScraper:
    """Get scraper instance"""
    return scraper
