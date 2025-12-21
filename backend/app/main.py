"""Main FastAPI application for Telangana eProcurement Tender Scraper"""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.config import settings
from app.database import engine, Base
from app.routes import tenders, chat, bids
from app.services.scheduler import get_scheduler
import logging

# Configure logging
logging.basicConfig(
    level=getattr(logging, settings.LOG_LEVEL),
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)

logger = logging.getLogger(__name__)

# Create database tables
Base.metadata.create_all(bind=engine)

# Create FastAPI app
app = FastAPI(
    title="Telangana eProcurement Tender Scraper",
    description="Automated tender scraping and RAG-based search system for Telangana eProcurement portal",
    version="1.0.0",
    docs_url="/api/docs",
    redoc_url="/api/redoc"
)

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Allow all origins in development
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(tenders.router)
app.include_router(chat.router)
app.include_router(bids.router)


@app.on_event("startup")
async def startup_event():
    """Start the automatic scraper scheduler on app startup"""
    logger.info("Starting Telangana Tender Scraper application...")
    
    # Start scheduler (runs every 6 hours)
    scheduler = get_scheduler()
    scheduler.start(hours=6)
    
    logger.info("Automatic scraper scheduled successfully")


@app.on_event("shutdown")
async def shutdown_event():
    """Stop the scheduler on app shutdown"""
    logger.info("Shutting down application...")
    
    scheduler = get_scheduler()
    scheduler.stop()


@app.get("/")
def root():
    """Root endpoint"""
    return {
        "name": "Telangana eProcurement Tender Scraper",
        "version": "1.0.0",
        "description": "Automated tender scraping system",
        "source": "https://tender.telangana.gov.in/",
        "docs": "/api/docs"
    }


@app.get("/api/health")
def health_check():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "service": "Telangana Tender Scraper"
    }


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "app.main:app",
        host="0.0.0.0",
        port=8000,
        reload=settings.DEBUG
    )
