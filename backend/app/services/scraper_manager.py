"""Tender scraper manager - handles database updates and scraping logic"""
from sqlalchemy.orm import Session
from app.models import Tender, TenderDocument, ScraperLog
from app.services.telangana_scraper import get_scraper
from app.services.vector_store import get_vector_store
from datetime import datetime, timedelta
import logging
from typing import Dict, List

logger = logging.getLogger(__name__)

class TenderScraperManager:
    """Manages tender scraping and database updates"""
    
    def __init__(self, db: Session):
        self.db = db
        self.scraper = get_scraper()
        self.vector_store = get_vector_store()  # Initialize vector store
        self.stats = {
            'found': 0,
            'added': 0,
            'updated': 0,
            'closed': 0
        }
    
    def run_full_scrape(self) -> Dict:
        """
        Run complete scraping process:
        1. Scrape tender list
        2. Update database
        3. Mark closed tenders
        4. Log results
        """
        start_time = datetime.now()
        log_entry = ScraperLog(scrape_time=start_time)
        
        try:
            logger.info("Starting full tender scrape...")
            
            # Step 1: Scrape tender list
            tenders_data = self.scraper.scrape_tender_list()
            self.stats['found'] = len(tenders_data)
            
            logger.info(f"Scraped {len(tenders_data)} tenders from portal")
            
            # Step 2: Process each tender
            for tender_data in tenders_data:
                try:
                    self.process_tender(tender_data)
                except Exception as e:
                    logger.error(f"Error processing tender {tender_data.get('tender_id')}: {e}")
                    continue
            
            # Step 3: Mark tenders as closed if past closing date
            self.mark_closed_tenders()
            
            # Step 4: Log results
            duration = (datetime.now() - start_time).seconds
            
            log_entry.status = 'SUCCESS'
            log_entry.tenders_found = self.stats['found']
            log_entry.tenders_added = self.stats['added']
            log_entry.tenders_updated = self.stats['updated']
            log_entry.tenders_closed = self.stats['closed']
            log_entry.duration_seconds = duration
            
            self.db.add(log_entry)
            self.db.commit()
            
            logger.info(f"Scrape completed: {self.stats}")
            
            return {
                'status': 'success',
                'stats': self.stats,
                'duration': duration
            }
            
        except Exception as e:
            logger.error(f"Scrape failed: {e}")
            
            log_entry.status = 'FAILED'
            log_entry.error_message = str(e)
            log_entry.duration_seconds = (datetime.now() - start_time).seconds
            
            self.db.add(log_entry)
            self.db.commit()
            
            return {
                'status': 'failed',
                'error': str(e)
            }
    
    def process_tender(self, tender_data: Dict):
        """
        Process a single tender - INSERT or UPDATE
        
        Args:
            tender_data: Dictionary with tender information
        """
        tender_id = tender_data.get('tender_id')
        
        if not tender_id:
            logger.warning("Tender ID missing, skipping")
            return
        
        # Check if tender exists
        existing_tender = self.db.query(Tender).filter(
            Tender.tender_id == tender_id
        ).first()
        
        if existing_tender:
            # UPDATE existing tender
            updated = self.update_tender(existing_tender, tender_data)
            if updated:
                self.stats['updated'] += 1
        else:
            # INSERT new tender
            self.insert_tender(tender_data)
            self.stats['added'] += 1
    
    def insert_tender(self, tender_data: Dict):
        """Insert new tender into database"""
        tender = Tender(
            tender_id=tender_data.get('tender_id'),
            title=tender_data.get('title'),
            department=tender_data.get('department'),
            publish_date=tender_data.get('publish_date'),
            close_date=tender_data.get('close_date'),
            status=tender_data.get('status', 'OPEN'),
            detail_url=tender_data.get('detail_url'),
            last_scraped=datetime.now()
        )
        
        self.db.add(tender)
        self.db.commit()
        
        # Add to vector database for RAG search
        try:
            self.vector_store.add_tender(tender.id, {
                "tender_id": tender.tender_id,
                "title": tender.title,
                "department": tender.department,
                "status": tender.status,
                "publish_date": tender.publish_date,
                "close_date": tender.close_date,
            })
        except Exception as e:
            logger.error(f"Error adding tender to vector store: {e}")
        
        # Scrape and add documents if detail URL exists
        if tender_data.get('detail_url'):
            try:
                self.scrape_and_add_documents(tender.id, tender_data['detail_url'])
            except Exception as e:
                logger.error(f"Error scraping documents for tender {tender.tender_id}: {e}")
        
        logger.info(f"Inserted new tender: {tender.tender_id}")
    
    def update_tender(self, existing_tender: Tender, new_data: Dict) -> bool:
        """
        Update existing tender if data changed
        
        Returns:
            True if updated, False if no changes
        """
        updated = False
        
        # Check and update fields
        if existing_tender.title != new_data.get('title'):
            existing_tender.title = new_data.get('title')
            updated = True
        
        if existing_tender.department != new_data.get('department'):
            existing_tender.department = new_data.get('department')
            updated = True
        
        if existing_tender.status != new_data.get('status'):
            existing_tender.status = new_data.get('status')
            updated = True
        
        if new_data.get('close_date') and existing_tender.close_date != new_data.get('close_date'):
            existing_tender.close_date = new_data.get('close_date')
            updated = True
        
        if updated:
            existing_tender.last_updated = datetime.now()
            existing_tender.last_scraped = datetime.now()
            self.db.commit()
            logger.info(f"Updated tender: {existing_tender.tender_id}")
        
        return updated
    
    def scrape_and_add_documents(self, tender_id: str, detail_url: str):
        """Scrape documents from detail page and add to database"""
        details = self.scraper.scrape_tender_details(detail_url)
        
        # Remove old documents
        self.db.query(TenderDocument).filter(
            TenderDocument.tender_id == tender_id
        ).delete()
        
        # Add new documents
        for doc_data in details.get('documents', []):
            document = TenderDocument(
                tender_id=tender_id,
                document_name=doc_data.get('document_name'),
                document_url=doc_data.get('document_url'),
                document_type=doc_data.get('document_type')
            )
            self.db.add(document)
        
        self.db.commit()
        logger.info(f"Added {len(details.get('documents', []))} documents for tender {tender_id}")
    
    def mark_closed_tenders(self):
        """Mark tenders as CLOSED if closing date has passed"""
        now = datetime.now()
        
        closed_count = self.db.query(Tender).filter(
            Tender.close_date < now,
            Tender.status == 'OPEN'
        ).update({
            'status': 'CLOSED',
            'last_updated': now
        })
        
        self.db.commit()
        self.stats['closed'] = closed_count
        
        logger.info(f"Marked {closed_count} tenders as CLOSED")
