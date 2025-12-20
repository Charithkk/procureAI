"""Email ingestion service for automatic tender imports"""
import imaplib
import email
from email.header import decode_header
import logging
from typing import List, Dict, Optional
from datetime import datetime
import io

logger = logging.getLogger(__name__)

class EmailIngestionService:
    """Service to monitor email inbox and extract tender documents"""
    
    def __init__(self, email_server: str, email_user: str, email_password: str):
        self.email_server = email_server
        self.email_user = email_user
        self.email_password = email_password
        self.imap = None
    
    def connect(self):
        """Connect to email server"""
        try:
            self.imap = imaplib.IMAP4_SSL(self.email_server)
            self.imap.login(self.email_user, self.email_password)
            logger.info(f"Connected to email server: {self.email_server}")
            return True
        except Exception as e:
            logger.error(f"Failed to connect to email server: {e}")
            return False
    
    def disconnect(self):
        """Disconnect from email server"""
        if self.imap:
            try:
                self.imap.close()
                self.imap.logout()
            except:
                pass
    
    def fetch_tender_emails(self, folder: str = "INBOX", unread_only: bool = True) -> List[Dict]:
        """
        Fetch emails containing tender documents
        
        Args:
            folder: Email folder to search
            unread_only: Only fetch unread emails
            
        Returns:
            List of email data with attachments
        """
        if not self.imap:
            if not self.connect():
                return []
        
        try:
            self.imap.select(folder)
            
            # Search for emails with tender keywords
            search_criteria = '(UNSEEN)' if unread_only else 'ALL'
            _, message_numbers = self.imap.search(None, search_criteria)
            
            tender_emails = []
            
            for num in message_numbers[0].split():
                _, msg_data = self.imap.fetch(num, '(RFC822)')
                
                email_body = msg_data[0][1]
                email_message = email.message_from_bytes(email_body)
                
                # Extract email metadata
                subject = self._decode_header(email_message["Subject"])
                from_addr = email_message.get("From")
                date = email_message.get("Date")
                
                # Check if subject contains tender-related keywords
                tender_keywords = ['tender', 'rfp', 'rfq', 'bid', 'procurement', 'quotation']
                if not any(keyword in subject.lower() for keyword in tender_keywords):
                    continue
                
                # Extract attachments
                attachments = []
                for part in email_message.walk():
                    if part.get_content_maintype() == 'multipart':
                        continue
                    if part.get('Content-Disposition') is None:
                        continue
                    
                    filename = part.get_filename()
                    if filename and filename.lower().endswith('.pdf'):
                        file_data = part.get_payload(decode=True)
                        attachments.append({
                            'filename': filename,
                            'data': file_data,
                            'size': len(file_data)
                        })
                
                if attachments:
                    tender_emails.append({
                        'subject': subject,
                        'from': from_addr,
                        'date': date,
                        'attachments': attachments,
                        'email_id': num.decode()
                    })
                    
                    logger.info(f"Found tender email: {subject} with {len(attachments)} PDFs")
            
            return tender_emails
            
        except Exception as e:
            logger.error(f"Error fetching tender emails: {e}")
            return []
        finally:
            self.disconnect()
    
    def mark_as_processed(self, email_id: str):
        """Mark email as read/processed"""
        try:
            if not self.imap:
                self.connect()
            self.imap.store(email_id.encode(), '+FLAGS', '\\Seen')
        except Exception as e:
            logger.error(f"Error marking email as processed: {e}")
    
    def _decode_header(self, header):
        """Decode email header"""
        if header is None:
            return ""
        decoded = decode_header(header)
        if decoded[0][1]:
            return decoded[0][0].decode(decoded[0][1])
        return str(decoded[0][0])


# Global service instance
email_service: Optional[EmailIngestionService] = None

def get_email_service() -> Optional[EmailIngestionService]:
    """Get or create email service instance"""
    global email_service
    
    if email_service is None:
        # Initialize from config
        from app.config import settings
        
        # These should be in .env
        email_server = getattr(settings, 'EMAIL_SERVER', 'imap.gmail.com')
        email_user = getattr(settings, 'EMAIL_USER', None)
        email_password = getattr(settings, 'EMAIL_PASSWORD', None)
        
        if email_user and email_password:
            email_service = EmailIngestionService(email_server, email_user, email_password)
        else:
            logger.warning("Email credentials not configured")
    
    return email_service
