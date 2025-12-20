"""Web scraping service for government tender portals"""
import requests
from bs4 import BeautifulSoup
from typing import List, Dict, Optional
import logging
from datetime import datetime
import re

logger = logging.getLogger(__name__)

class TenderScrapingService:
    """Service to scrape tender notices from government portals"""
    
    def __init__(self):
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        })
    
    def scrape_gem_portal(self, max_results: int = 10) -> List[Dict]:
        """
        Scrape tenders from GeM (Government e-Marketplace) portal
        
        Note: This is a simplified example. Real scraping would need to handle:
        - Login/authentication
        - Pagination
        - Rate limiting
        - CAPTCHA
        """
        tenders = []
        
        # Example: Mock data for demonstration
        # In production, you would scrape actual government portals
        logger.info("Scraping GeM portal for tenders...")
        
        # Simulate scraping results
        mock_tenders = [
            {
                'source': 'GeM Portal',
                'tender_id': 'GEM/2025/B/12345',
                'title': 'Supply of IT Equipment for Government Office',
                'department': 'Department of Electronics',
                'published_date': '2025-01-15',
                'closing_date': '2025-02-15',
                'description': 'Tender for supply and installation of computers, servers',
                'estimated_value': '₹50,00,000',
                'document_url': 'https://gem.gov.in/tender/12345.pdf',
                'scraped_at': datetime.now().isoformat()
            },
            {
                'source': 'GeM Portal',
                'tender_id': 'GEM/2025/B/12346',
                'title': 'Road Construction Project - Phase 2',
                'department': 'Public Works Department',
                'published_date': '2025-01-10',
                'closing_date': '2025-02-20',
                'description': 'Construction of 10km road with drainage system',
                'estimated_value': '₹2,00,00,000',
                'document_url': 'https://gem.gov.in/tender/12346.pdf',
                'scraped_at': datetime.now().isoformat()
            }
        ]
        
        return mock_tenders[:max_results]
    
    def scrape_eprocurement_portal(self, max_results: int = 10) -> List[Dict]:
        """
        Scrape tenders from state e-procurement portals
        """
        logger.info("Scraping e-Procurement portal for tenders...")
        
        # Mock data for demonstration
        mock_tenders = [
            {
                'source': 'e-Procurement Portal',
                'tender_id': 'EPRC/2025/001',
                'title': 'Medical Equipment Supply for District Hospital',
                'department': 'Health Department',
                'published_date': '2025-01-12',
                'closing_date': '2025-02-12',
                'description': 'Supply of medical equipment and instruments',
                'estimated_value': '₹75,00,000',
                'document_url': 'https://eprocure.gov.in/tender/001.pdf',
                'scraped_at': datetime.now().isoformat()
            }
        ]
        
        return mock_tenders[:max_results]
    
    def scrape_all_portals(self, max_per_portal: int = 5) -> List[Dict]:
        """
        Scrape all configured government tender portals
        """
        all_tenders = []
        
        try:
            all_tenders.extend(self.scrape_gem_portal(max_per_portal))
        except Exception as e:
            logger.error(f"Error scraping GeM portal: {e}")
        
        try:
            all_tenders.extend(self.scrape_eprocurement_portal(max_per_portal))
        except Exception as e:
            logger.error(f"Error scraping e-Procurement portal: {e}")
        
        logger.info(f"Total tenders scraped: {len(all_tenders)}")
        return all_tenders
    
    def download_tender_document(self, url: str) -> Optional[bytes]:
        """
        Download tender document PDF from URL
        
        Args:
            url: URL of the tender document
            
        Returns:
            PDF file bytes or None if download fails
        """
        try:
            response = self.session.get(url, timeout=30)
            response.raise_for_status()
            
            if 'application/pdf' in response.headers.get('Content-Type', ''):
                return response.content
            else:
                logger.warning(f"URL does not point to a PDF: {url}")
                return None
                
        except Exception as e:
            logger.error(f"Error downloading tender document from {url}: {e}")
            return None


# Global service instance
scraping_service = TenderScrapingService()

def get_scraping_service() -> TenderScrapingService:
    """Get scraping service instance"""
    return scraping_service
