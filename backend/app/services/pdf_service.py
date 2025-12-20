"""PDF processing utilities"""
import fitz  # PyMuPDF
import pdfplumber
from typing import Optional
import logging

logger = logging.getLogger(__name__)


class PDFProcessor:
    """Utility for processing PDF documents"""
    
    @staticmethod
    def extract_text_pymupdf(pdf_path: str) -> str:
        """Extract text from PDF using PyMuPDF"""
        try:
            doc = fitz.open(pdf_path)
            text = ""
            for page in doc:
                text += page.get_text()
            doc.close()
            return text
        except Exception as e:
            logger.error(f"Error extracting text with PyMuPDF: {e}")
            return ""
    
    @staticmethod
    def extract_text_pdfplumber(pdf_path: str) -> str:
        """Extract text from PDF using pdfplumber (better for tables)"""
        try:
            text = ""
            with pdfplumber.open(pdf_path) as pdf:
                for page in pdf.pages:
                    page_text = page.extract_text()
                    if page_text:
                        text += page_text + "\n"
            return text
        except Exception as e:
            logger.error(f"Error extracting text with pdfplumber: {e}")
            return ""
    
    @staticmethod
    def extract_text(pdf_path: str, method: str = "pymupdf") -> str:
        """
        Extract text from PDF using specified method
        
        Args:
            pdf_path: Path to PDF file
            method: 'pymupdf' or 'pdfplumber'
        
        Returns:
            Extracted text content
        """
        if method == "pdfplumber":
            return PDFProcessor.extract_text_pdfplumber(pdf_path)
        else:
            return PDFProcessor.extract_text_pymupdf(pdf_path)
    
    @staticmethod
    def get_page_count(pdf_path: str) -> int:
        """Get number of pages in PDF"""
        try:
            doc = fitz.open(pdf_path)
            count = len(doc)
            doc.close()
            return count
        except Exception as e:
            logger.error(f"Error getting page count: {e}")
            return 0


pdf_processor = PDFProcessor()
