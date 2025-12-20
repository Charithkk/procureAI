"""Automatic scheduler for tender scraping using APScheduler"""
from apscheduler.schedulers.background import BackgroundScheduler
from apscheduler.triggers.interval import IntervalTrigger
from app.database import SessionLocal
from app.services.scraper_manager import TenderScraperManager
import logging

logger = logging.getLogger(__name__)

class TenderScraperScheduler:
    """Background scheduler for automatic tender scraping"""
    
    def __init__(self):
        self.scheduler = BackgroundScheduler()
        self.running = False
    
    def scrape_job(self):
        """Job function that runs the scraper"""
        logger.info("Scheduled scrape job started")
        
        db = SessionLocal()
        try:
            manager = TenderScraperManager(db)
            result = manager.run_full_scrape()
            logger.info(f"Scheduled scrape completed: {result}")
        except Exception as e:
            logger.error(f"Scheduled scrape failed: {e}")
        finally:
            db.close()
    
    def start(self, hours: int = 6):
        """
        Start the scheduler
        
        Args:
            hours: Interval in hours between scrapes (default: 6)
        """
        if self.running:
            logger.warning("Scheduler already running")
            return
        
        # Add job to run every X hours
        self.scheduler.add_job(
            self.scrape_job,
            trigger=IntervalTrigger(hours=hours),
            id='tender_scraper',
            name='Telangana Tender Scraper',
            replace_existing=True
        )
        
        self.scheduler.start()
        self.running = True
        
        logger.info(f"Tender scraper scheduled to run every {hours} hours")
    
    def stop(self):
        """Stop the scheduler"""
        if self.scheduler.running:
            self.scheduler.shutdown()
            self.running = False
            logger.info("Scheduler stopped")
    
    def run_now(self):
        """Trigger an immediate scrape"""
        logger.info("Manual trigger: running scrape immediately")
        self.scrape_job()


# Global scheduler instance
scheduler = TenderScraperScheduler()

def get_scheduler() -> TenderScraperScheduler:
    """Get scheduler instance"""
    return scheduler
