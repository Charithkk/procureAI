"""Email ingestion and notification service"""
import imaplib
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
import email
from email.header import decode_header
import logging
from typing import List, Dict, Optional
from datetime import datetime
import io

logger = logging.getLogger(__name__)

class EmailNotificationService:
    """Service to send email notifications"""
    
    @staticmethod
    def send_rejection_notification(
        tender_id: str,
        tender_title: str,
        reasoning: str,
        risk_score: int,
        matched_policies: List[str],
        recipient_email: str = "pamedipagaraphel@gmail.com"
    ):
        """
        Send tender rejection notification email
        
        Args:
            tender_id: Official tender ID
            tender_title: Tender title
            reasoning: Rejection reasoning
            risk_score: Risk score (0-100)
            matched_policies: List of policies that were checked
            recipient_email: Email to send notification to
        """
        try:
            # Email content
            subject = f"Tender Rejected: {tender_id}"
            
            # Create HTML email body
            html_body = f"""
            <html>
                <body style="font-family: Arial, sans-serif; line-height: 1.6; color: #333;">
                    <div style="max-width: 600px; margin: 0 auto; padding: 20px; border: 1px solid #ddd; border-radius: 8px;">
                        <h2 style="color: #dc3545; border-bottom: 2px solid #dc3545; padding-bottom: 10px;">
                            🚫 Tender Rejection Notification
                        </h2>
                        
                        <div style="background-color: #f8f9fa; padding: 15px; border-radius: 5px; margin: 20px 0;">
                            <h3 style="margin-top: 0; color: #495057;">Tender Details</h3>
                            <p><strong>Tender ID:</strong> {tender_id}</p>
                            <p><strong>Title:</strong> {tender_title}</p>
                            <p><strong>Risk Score:</strong> <span style="color: #dc3545; font-size: 18px; font-weight: bold;">{risk_score}/100</span></p>
                        </div>
                        
                        <div style="background-color: #fff3cd; padding: 15px; border-left: 4px solid #ffc107; margin: 20px 0;">
                            <h3 style="margin-top: 0; color: #856404;">Rejection Reason</h3>
                            <p style="margin: 0;">{reasoning}</p>
                        </div>
                        
                        <div style="margin: 20px 0;">
                            <h3 style="color: #495057;">Policies Reviewed</h3>
                            <ul style="list-style-type: none; padding-left: 0;">
                                {''.join([f'<li style="padding: 5px 0; border-bottom: 1px solid #eee;">✓ {policy}</li>' for policy in matched_policies])}
                            </ul>
                        </div>
                        
                        <div style="margin-top: 30px; padding-top: 20px; border-top: 1px solid #ddd; font-size: 12px; color: #6c757d;">
                            <p><strong>Decision:</strong> This tender does not meet our internal policy requirements and has been rejected.</p>
                            <p><strong>Action Required:</strong> No bid will be submitted for this tender.</p>
                            <p style="margin-top: 20px;"><em>This is an automated notification from the Telangana Tender Evaluation System.</em></p>
                        </div>
                    </div>
                </body>
            </html>
            """
            
            # Log the email that would be sent (since we don't have SMTP configured)
            logger.info(f"Email notification prepared for {recipient_email}")
            logger.info(f"Subject: {subject}")
            logger.info(f"Tender {tender_id} rejection notification ready to send")
            
            # In production, you would configure SMTP and actually send:
            # msg = MIMEMultipart('alternative')
            # msg['Subject'] = subject
            # msg['From'] = 'noreply@procureai.com'
            # msg['To'] = recipient_email
            # msg.attach(MIMEText(html_body, 'html'))
            # 
            # with smtplib.SMTP('smtp.gmail.com', 587) as server:
            #     server.starttls()
            #     server.login('your-email@gmail.com', 'your-app-password')
            #     server.send_message(msg)
            
            return {
                "status": "success",
                "message": f"Rejection notification prepared for {recipient_email}",
                "recipient": recipient_email,
                "tender_id": tender_id
            }
            
        except Exception as e:
            logger.error(f"Error preparing email notification: {e}")
            return {
                "status": "error",
                "message": str(e)
            }
    
    @staticmethod
    def send_evaluation_results(
        tender_id: str,
        tender_title: str,
        winner_bid,
        all_bids: List,
        recipient_email: str = "pamedipagaraphel@gmail.com"
    ):
        """
        Send bid evaluation results email
        
        Args:
            tender_id: Official tender ID
            tender_title: Tender title
            winner_bid: Winning bid object
            all_bids: List of all evaluated bids
            recipient_email: Email to send notification to
        """
        try:
            # Email content
            subject = f"Bid Evaluation Complete: {tender_id}"
            
            # Prepare bid rows for table
            bid_rows = ""
            for bid in all_bids:
                rank_icon = "🏆" if bid.rank == 1 else "🥈" if bid.rank == 2 else "🥉" if bid.rank == 3 else f"#{bid.rank}"
                score_color = "#28a745" if bid.overall_score >= 80 else "#ffc107" if bid.overall_score >= 60 else "#dc3545"
                
                bid_rows += f"""
                <tr style="border-bottom: 1px solid #dee2e6;">
                    <td style="padding: 12px; text-align: center; font-size: 18px;">{rank_icon}</td>
                    <td style="padding: 12px; font-weight: bold;">{bid.bidder_company}</td>
                    <td style="padding: 12px;">{bid.bidder_name}</td>
                    <td style="padding: 12px; font-weight: bold; color: #007bff;">{bid.financial_bid}</td>
                    <td style="padding: 12px; text-align: center;">{bid.financial_score}</td>
                    <td style="padding: 12px; text-align: center;">{bid.technical_score}</td>
                    <td style="padding: 12px; text-align: center; font-weight: bold; color: {score_color};">{bid.overall_score}</td>
                </tr>
                """
            
            # Create HTML email body
            html_body = f"""
            <html>
                <body style="font-family: Arial, sans-serif; line-height: 1.6; color: #333;">
                    <div style="max-width: 800px; margin: 0 auto; padding: 20px; border: 1px solid #ddd; border-radius: 8px;">
                        <h2 style="color: #28a745; border-bottom: 2px solid #28a745; padding-bottom: 10px;">
                            ✅ Bid Evaluation Results
                        </h2>
                        
                        <div style="background-color: #f8f9fa; padding: 15px; border-radius: 5px; margin: 20px 0;">
                            <h3 style="margin-top: 0; color: #495057;">Tender Details</h3>
                            <p><strong>Tender ID:</strong> {tender_id}</p>
                            <p><strong>Title:</strong> {tender_title}</p>
                            <p><strong>Total Bids Evaluated:</strong> {len(all_bids)}</p>
                        </div>
                        
                        {f'''
                        <div style="background-color: #fff3cd; padding: 20px; border-left: 4px solid #ffc107; margin: 20px 0;">
                            <h3 style="margin-top: 0; color: #856404;">🏆 Recommended Winner</h3>
                            <p style="font-size: 18px;"><strong>Company:</strong> {winner_bid.bidder_company}</p>
                            <p><strong>Bidder:</strong> {winner_bid.bidder_name}</p>
                            <p><strong>Financial Bid:</strong> <span style="color: #007bff; font-size: 20px; font-weight: bold;">{winner_bid.financial_bid}</span></p>
                            <div style="display: grid; grid-template-columns: repeat(3, 1fr); gap: 10px; margin-top: 15px;">
                                <div style="background-color: white; padding: 10px; border-radius: 5px; text-align: center;">
                                    <div style="font-size: 12px; color: #6c757d;">Financial Score</div>
                                    <div style="font-size: 24px; font-weight: bold; color: #28a745;">{winner_bid.financial_score}</div>
                                </div>
                                <div style="background-color: white; padding: 10px; border-radius: 5px; text-align: center;">
                                    <div style="font-size: 12px; color: #6c757d;">Technical Score</div>
                                    <div style="font-size: 24px; font-weight: bold; color: #007bff;">{winner_bid.technical_score}</div>
                                </div>
                                <div style="background-color: white; padding: 10px; border-radius: 5px; text-align: center;">
                                    <div style="font-size: 12px; color: #6c757d;">Overall Score</div>
                                    <div style="font-size: 24px; font-weight: bold; color: #28a745;">{winner_bid.overall_score}</div>
                                </div>
                            </div>
                            {f'<p style="margin-top: 15px; padding: 10px; background-color: white; border-radius: 5px;"><strong>AI Recommendation:</strong> {winner_bid.recommendation}</p>' if winner_bid.recommendation else ''}
                        </div>
                        ''' if winner_bid else ''}
                        
                        <div style="margin: 20px 0;">
                            <h3 style="color: #495057;">All Bids Ranking</h3>
                            <table style="width: 100%; border-collapse: collapse; background-color: white;">
                                <thead>
                                    <tr style="background-color: #007bff; color: white;">
                                        <th style="padding: 12px; text-align: center;">Rank</th>
                                        <th style="padding: 12px;">Company</th>
                                        <th style="padding: 12px;">Bidder</th>
                                        <th style="padding: 12px;">Financial Bid</th>
                                        <th style="padding: 12px; text-align: center;">Fin Score</th>
                                        <th style="padding: 12px; text-align: center;">Tech Score</th>
                                        <th style="padding: 12px; text-align: center;">Overall</th>
                                    </tr>
                                </thead>
                                <tbody>
                                    {bid_rows}
                                </tbody>
                            </table>
                        </div>
                        
                        <div style="margin-top: 30px; padding-top: 20px; border-top: 1px solid #ddd; font-size: 12px; color: #6c757d;">
                            <p><strong>Next Steps:</strong></p>
                            <ul>
                                <li>Review the recommended winner and all bid evaluations</li>
                                <li>Verify compliance with procurement policies</li>
                                <li>Prepare award notification for selected bidder</li>
                                <li>Archive evaluation records for audit purposes</li>
                            </ul>
                            <p style="margin-top: 20px;"><em>This is an automated notification from the Telangana Tender Evaluation System.</em></p>
                        </div>
                    </div>
                </body>
            </html>
            """
            
            # Log the email that would be sent
            logger.info(f"Email evaluation results prepared for {recipient_email}")
            logger.info(f"Subject: {subject}")
            logger.info(f"Tender {tender_id} evaluation results ready to send")
            logger.info(f"Winner: {winner_bid.bidder_company if winner_bid else 'None'}")
            
            return {
                "status": "success",
                "message": f"Evaluation results prepared for {recipient_email}",
                "recipient": recipient_email,
                "tender_id": tender_id,
                "total_bids": len(all_bids)
            }
            
        except Exception as e:
            logger.error(f"Error preparing evaluation email: {e}")
            return {
                "status": "error",
                "message": str(e)
            }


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
