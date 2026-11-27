import os
from twilio.rest import Client
from dotenv import load_dotenv
import logging

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Load environment variables
load_dotenv()

# Twilio credentials (for WhatsApp/email)
TWILIO_ACCOUNT_SID = os.getenv('TWILIO_ACCOUNT_SID')
TWILIO_AUTH_TOKEN = os.getenv('TWILIO_AUTH_TOKEN')
TWILIO_PHONE_NUMBER = os.getenv('TWILIO_PHONE_NUMBER')

# Email configuration
SMTP_SERVER = os.getenv('SMTP_SERVER')
SMTP_PORT = os.getenv('SMTP_PORT', 587)
SMTP_USERNAME = os.getenv('SMTP_USERNAME')
SMTP_PASSWORD = os.getenv('SMTP_PASSWORD')
EMAIL_FROM = os.getenv('EMAIL_FROM')

class Notifier:
    def __init__(self):
        self.twilio_client = None
        if TWILIO_ACCOUNT_SID and TWILIO_AUTH_TOKEN:
            try:
                self.twilio_client = Client(TWILIO_ACCOUNT_SID, TWILIO_AUTH_TOKEN)
            except Exception as e:
                logger.error(f"Failed to initialize Twilio client: {e}")
    
    def send_whatsapp(self, to_number, message):
        """Send WhatsApp notification using Twilio"""
        if not self.twilio_client:
            logger.warning("Twilio client not initialized. WhatsApp notifications disabled.")
            return False
            
        try:
            message = self.twilio_client.messages.create(
                body=message,
                from_=f'whatsapp:{TWILIO_PHONE_NUMBER}',
                to=f'whatsapp:{to_number}'
            )
            logger.info(f"WhatsApp notification sent to {to_number}: {message.sid}")
            return True
        except Exception as e:
            logger.error(f"Failed to send WhatsApp notification: {e}")
            return False
    
    def send_email(self, to_email, subject, message):
        """Send email notification"""
        if not all([SMTP_SERVER, SMTP_USERNAME, SMTP_PASSWORD, EMAIL_FROM]):
            logger.warning("Email configuration incomplete. Email notifications disabled.")
            return False
            
        try:
            import smtplib
            from email.mime.text import MIMEText
            from email.mime.multipart import MIMEMultipart
            
            msg = MIMEMultipart()
            msg['From'] = EMAIL_FROM
            msg['To'] = to_email
            msg['Subject'] = subject
            
            msg.attach(MIMEText(message, 'plain'))
            
            with smtplib.SMTP(SMTP_SERVER, SMTP_PORT) as server:
                server.starttls()
                server.login(SMTP_USERNAME, SMTP_PASSWORD)
                server.send_message(msg)
                
            logger.info(f"Email notification sent to {to_email}")
            return True
            
        except Exception as e:
            logger.error(f"Failed to send email notification: {e}")
            return False

# Global instance
notifier = Notifier()

def send_notification(contact, message, notification_type='whatsapp', subject=None):
    """
    Send notification via the specified channel
    
    Args:
        contact: Phone number (for WhatsApp) or email address
        message: The message content
        notification_type: 'whatsapp' or 'email'
        subject: Required for email notifications
    """
    if notification_type.lower() == 'whatsapp':
        return notifier.send_whatsapp(contact, message)
    elif notification_type.lower() == 'email':
        if not subject:
            subject = "Smart Road Reporter - Status Update"
        return notifier.send_email(contact, subject, message)
    else:
        logger.warning(f"Unsupported notification type: {notification_type}")
        return False
