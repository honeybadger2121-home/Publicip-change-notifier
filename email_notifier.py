import smtplib
import logging
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from datetime import datetime
from typing import Optional

class EmailNotifier:
    """Service to send email notifications when public IP changes."""
    
    def __init__(self, smtp_server: str, smtp_port: int, username: str, password: str, notification_email: str):
        self.smtp_server = smtp_server
        self.smtp_port = smtp_port
        self.username = username
        self.password = password
        self.notification_email = notification_email
        self.logger = logging.getLogger(__name__)
    
    def send_ip_change_notification(self, old_ip: Optional[str], new_ip: str) -> bool:
        """
        Send email notification about IP address change.
        
        Args:
            old_ip (str): Previous IP address (None if first run)
            new_ip (str): New IP address
            
        Returns:
            bool: True if email sent successfully, False otherwise
        """
        try:
            # Create message
            msg = MIMEMultipart()
            msg['From'] = self.username
            msg['To'] = self.notification_email
            msg['Subject'] = "Public IP Address Changed - VPN Update Required"
            
            # Create email body
            timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            
            if old_ip:
                body = f"""
Hello Benjamin,

Your public IP address has changed and requires attention for your VPN project.

Previous IP: {old_ip}
New IP: {new_ip}
Changed at: {timestamp}

Action Required:
Please update your VPN configuration with the new IP address.
VPN Project: https://github.com/honeybadger2121-home/VPN-project.git

This notification was sent automatically by your IP monitoring service.

Best regards,
Public IP Monitor
                """.strip()
            else:
                body = f"""
Hello Benjamin,

Your IP monitoring service has started successfully.

Current Public IP: {new_ip}
Started at: {timestamp}

Your VPN project can be found at:
https://github.com/honeybadger2121-home/VPN-project.git

This notification confirms the monitoring service is active and working.

Best regards,
Public IP Monitor
                """.strip()
            
            msg.attach(MIMEText(body, 'plain'))
            
            # Send email
            with smtplib.SMTP(self.smtp_server, self.smtp_port) as server:
                server.starttls()
                server.login(self.username, self.password)
                server.send_message(msg)
            
            self.logger.info(f"Email notification sent successfully to {self.notification_email}")
            return True
            
        except smtplib.SMTPException as e:
            self.logger.error(f"SMTP error sending email: {str(e)}")
            return False
        except Exception as e:
            self.logger.error(f"Unexpected error sending email: {str(e)}")
            return False
    
    def send_test_email(self) -> bool:
        """
        Send a test email to verify email configuration.
        
        Returns:
            bool: True if test email sent successfully, False otherwise
        """
        try:
            msg = MIMEMultipart()
            msg['From'] = self.username
            msg['To'] = self.notification_email
            msg['Subject'] = "Test - IP Monitor Email Configuration"
            
            body = f"""
Hello Benjamin,

This is a test email from your Public IP monitoring service.

Timestamp: {datetime.now().strftime("%Y-%m-%d %H:%M:%S")}

If you receive this email, your email configuration is working correctly.

Best regards,
Public IP Monitor
            """.strip()
            
            msg.attach(MIMEText(body, 'plain'))
            
            with smtplib.SMTP(self.smtp_server, self.smtp_port) as server:
                server.starttls()
                server.login(self.username, self.password)
                server.send_message(msg)
            
            self.logger.info("Test email sent successfully")
            return True
            
        except Exception as e:
            self.logger.error(f"Error sending test email: {str(e)}")
            return False