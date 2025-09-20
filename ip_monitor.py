#!/usr/bin/env python3
"""
Public IP Change Notifier

A service that monitors your public IP address and sends email notifications
when it changes. Useful for maintaining VPN configurations and remote access.

Author: Created for Benjamin at Badger Technologies
Repository: https://github.com/honeybadger2121-home/Publicip-change-notifier
"""

import os
import sys
import logging
import argparse
import time
import schedule
from datetime import datetime
from dotenv import load_dotenv

from ip_checker import IPChecker
from email_notifier import EmailNotifier
from ip_storage import IPStorage

class IPMonitor:
    """Main application class for monitoring public IP changes."""
    
    def __init__(self, config_file: str = '.env'):
        """
        Initialize the IP monitor with configuration.
        
        Args:
            config_file (str): Path to the configuration file
        """
        # Load environment variables
        load_dotenv(config_file)
        
        # Setup logging
        self._setup_logging()
        self.logger = logging.getLogger(__name__)
        
        # Initialize components
        self._initialize_components()
        
        self.logger.info("IP Monitor initialized successfully")
    
    def _setup_logging(self):
        """Configure logging for the application."""
        log_file = os.getenv('LOG_FILE', 'ip_monitor.log')
        log_level = os.getenv('LOG_LEVEL', 'INFO').upper()
        
        logging.basicConfig(
            level=getattr(logging, log_level),
            format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
            handlers=[
                logging.FileHandler(log_file),
                logging.StreamHandler(sys.stdout)
            ]
        )
    
    def _initialize_components(self):
        """Initialize all service components."""
        try:
            # IP Checker
            primary_api = os.getenv('PRIMARY_IP_API', 'https://api.ipify.org')
            secondary_api = os.getenv('SECONDARY_IP_API', 'https://checkip.amazonaws.com')
            tertiary_api = os.getenv('TERTIARY_IP_API', 'https://icanhazip.com')
            
            self.ip_checker = IPChecker(primary_api, secondary_api, tertiary_api)
            
            # Email Notifier
            smtp_server = os.getenv('SMTP_SERVER')
            smtp_port = int(os.getenv('SMTP_PORT', '587'))
            email_username = os.getenv('EMAIL_USERNAME')
            email_password = os.getenv('EMAIL_PASSWORD')
            notification_email = os.getenv('NOTIFICATION_EMAIL')
            
            if not all([smtp_server, email_username, email_password, notification_email]):
                raise ValueError("Email configuration is incomplete. Please check your .env file.")
            
            self.email_notifier = EmailNotifier(
                smtp_server, smtp_port, email_username, email_password, notification_email
            )
            
            # IP Storage
            storage_file = os.getenv('IP_STORAGE_FILE', 'last_ip.txt')
            self.ip_storage = IPStorage(storage_file)
            
        except Exception as e:
            logging.error(f"Failed to initialize components: {str(e)}")
            sys.exit(1)
    
    def check_ip_once(self) -> bool:
        """
        Perform a single IP check and handle any changes.
        
        Returns:
            bool: True if check completed successfully, False otherwise
        """
        try:
            self.logger.info("Starting IP check...")
            
            # Get current IP
            current_ip = self.ip_checker.get_ip_with_retry()
            if not current_ip:
                self.logger.error("Failed to retrieve current IP address")
                return False
            
            # Check for changes
            has_changed, last_ip = self.ip_storage.has_ip_changed(current_ip)
            
            # Always display current IP
            print(f"Current Public IP: {current_ip}")
            
            if has_changed:
                if last_ip:
                    self.logger.info(f"IP changed from {last_ip} to {current_ip}")
                    print(f"IP Change Detected! Old: {last_ip} -> New: {current_ip}")
                else:
                    self.logger.info(f"First run - current IP: {current_ip}")
                    print("First run - monitoring started")
                
                # Send notification
                if self.email_notifier.send_ip_change_notification(last_ip, current_ip):
                    self.logger.info("Email notification sent successfully")
                    print("Email notification sent to benjamin@badgertechnologies.us")
                else:
                    self.logger.error("Failed to send email notification")
                    print("ERROR: Failed to send email notification")
                
                # Store new IP
                if self.ip_storage.store_ip(current_ip):
                    self.logger.info("New IP stored successfully")
                else:
                    self.logger.error("Failed to store new IP")
            else:
                self.logger.info(f"IP unchanged: {current_ip}")
                print("No change detected")
            
            return True
            
        except Exception as e:
            self.logger.error(f"Error during IP check: {str(e)}")
            print(f"ERROR: {str(e)}")
            return False
    
    def start_monitoring(self, interval_minutes: int = None):
        """
        Start continuous IP monitoring.
        
        Args:
            interval_minutes (int): Check interval in minutes (default from config)
        """
        if interval_minutes is None:
            interval_minutes = int(os.getenv('CHECK_INTERVAL_MINUTES', '15'))
        
        self.logger.info(f"Starting continuous monitoring (checking every {interval_minutes} minutes)")
        print(f"Starting IP monitoring service...")
        print(f"Check interval: {interval_minutes} minutes")
        print(f"Notification email: {os.getenv('NOTIFICATION_EMAIL')}")
        print(f"Press Ctrl+C to stop\n")
        
        # Schedule the job
        schedule.every(interval_minutes).minutes.do(self.check_ip_once)
        
        # Run initial check
        self.check_ip_once()
        
        try:
            while True:
                schedule.run_pending()
                time.sleep(1)
        except KeyboardInterrupt:
            self.logger.info("Monitoring stopped by user")
            print("\nMonitoring stopped.")
    
    def test_email(self) -> bool:
        """
        Send a test email to verify configuration.
        
        Returns:
            bool: True if test email sent successfully
        """
        print("Sending test email...")
        success = self.email_notifier.send_test_email()
        if success:
            print("Test email sent successfully!")
        else:
            print("Failed to send test email. Please check your configuration.")
        return success
    
    def show_status(self):
        """Display current status and configuration."""
        print("=== IP Monitor Status ===")
        print(f"Configuration file: {os.getenv('CONFIG_FILE', '.env')}")
        print(f"Notification email: {os.getenv('NOTIFICATION_EMAIL')}")
        print(f"Check interval: {os.getenv('CHECK_INTERVAL_MINUTES', '15')} minutes")
        print(f"Storage file: {os.getenv('IP_STORAGE_FILE', 'last_ip.txt')}")
        print(f"Log file: {os.getenv('LOG_FILE', 'ip_monitor.log')}")
        
        # Show current IP
        current_ip = self.ip_checker.get_public_ip()
        if current_ip:
            print(f"Current public IP: {current_ip}")
        else:
            print("Unable to retrieve current IP")
        
        # Show IP history
        history = self.ip_storage.get_ip_history(5)
        if history:
            print("\nRecent IP history:")
            for ip, timestamp in history:
                print(f"  {ip} - {timestamp}")
        else:
            print("\nNo IP history found")

def main():
    """Main entry point for the application."""
    parser = argparse.ArgumentParser(description="Public IP Change Notifier")
    parser.add_argument('--config', default='.env', help='Configuration file path')
    parser.add_argument('--check-once', action='store_true', help='Perform single IP check')
    parser.add_argument('--test-email', action='store_true', help='Send test email')
    parser.add_argument('--status', action='store_true', help='Show current status')
    parser.add_argument('--interval', type=int, help='Check interval in minutes')
    
    args = parser.parse_args()
    
    try:
        monitor = IPMonitor(args.config)
        
        if args.test_email:
            monitor.test_email()
        elif args.status:
            monitor.show_status()
        elif args.check_once:
            monitor.check_ip_once()
        else:
            monitor.start_monitoring(args.interval)
            
    except KeyboardInterrupt:
        print("\nExiting...")
        sys.exit(0)
    except Exception as e:
        print(f"ERROR: {str(e)}")
        sys.exit(1)

if __name__ == "__main__":
    main()