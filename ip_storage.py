import os
import logging
from typing import Optional
from datetime import datetime

class IPStorage:
    """Service to store and compare IP addresses to detect changes."""
    
    def __init__(self, storage_file: str):
        self.storage_file = storage_file
        self.logger = logging.getLogger(__name__)
    
    def get_last_ip(self) -> Optional[str]:
        """
        Retrieve the last stored IP address.
        
        Returns:
            str: Last stored IP address, None if no previous record exists
        """
        try:
            if not os.path.exists(self.storage_file):
                self.logger.info("No previous IP record found")
                return None
            
            with open(self.storage_file, 'r') as f:
                content = f.read().strip()
                if content:
                    lines = content.split('\n')
                    # Get the IP from the first line (most recent)
                    last_ip = lines[0].split(',')[0] if ',' in lines[0] else lines[0]
                    self.logger.info(f"Retrieved last IP: {last_ip}")
                    return last_ip
                else:
                    self.logger.info("Storage file is empty")
                    return None
                    
        except Exception as e:
            self.logger.error(f"Error reading IP storage file: {str(e)}")
            return None
    
    def store_ip(self, ip_address: str) -> bool:
        """
        Store the current IP address with timestamp.
        
        Args:
            ip_address (str): IP address to store
            
        Returns:
            bool: True if stored successfully, False otherwise
        """
        try:
            timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            
            # Read existing content
            existing_content = ""
            if os.path.exists(self.storage_file):
                with open(self.storage_file, 'r') as f:
                    existing_content = f.read()
            
            # Write new IP at the top
            with open(self.storage_file, 'w') as f:
                f.write(f"{ip_address},{timestamp}\n")
                # Keep some history (last 10 entries)
                if existing_content:
                    lines = existing_content.strip().split('\n')
                    for line in lines[:9]:  # Keep last 9 entries + new one = 10 total
                        if line.strip():
                            f.write(f"{line}\n")
            
            self.logger.info(f"Stored IP: {ip_address} at {timestamp}")
            return True
            
        except Exception as e:
            self.logger.error(f"Error storing IP address: {str(e)}")
            return False
    
    def has_ip_changed(self, current_ip: str) -> tuple[bool, Optional[str]]:
        """
        Check if the current IP is different from the last stored IP.
        
        Args:
            current_ip (str): Current IP address to compare
            
        Returns:
            tuple: (has_changed: bool, last_ip: Optional[str])
        """
        last_ip = self.get_last_ip()
        
        if last_ip is None:
            # First run - no previous IP to compare
            self.logger.info("First run detected - no previous IP to compare")
            return True, None
        
        has_changed = current_ip != last_ip
        
        if has_changed:
            self.logger.info(f"IP change detected: {last_ip} -> {current_ip}")
        else:
            self.logger.debug(f"IP unchanged: {current_ip}")
        
        return has_changed, last_ip
    
    def get_ip_history(self, limit: int = 10) -> list[tuple[str, str]]:
        """
        Get the history of IP addresses.
        
        Args:
            limit (int): Maximum number of entries to return
            
        Returns:
            list: List of (ip_address, timestamp) tuples
        """
        history = []
        
        try:
            if not os.path.exists(self.storage_file):
                return history
            
            with open(self.storage_file, 'r') as f:
                lines = f.read().strip().split('\n')
                
            for line in lines[:limit]:
                if line.strip() and ',' in line:
                    parts = line.split(',', 1)
                    if len(parts) == 2:
                        history.append((parts[0], parts[1]))
                        
        except Exception as e:
            self.logger.error(f"Error reading IP history: {str(e)}")
        
        return history
    
    def clear_history(self) -> bool:
        """
        Clear all stored IP history.
        
        Returns:
            bool: True if cleared successfully, False otherwise
        """
        try:
            if os.path.exists(self.storage_file):
                os.remove(self.storage_file)
                self.logger.info("IP history cleared")
            return True
        except Exception as e:
            self.logger.error(f"Error clearing IP history: {str(e)}")
            return False