import requests
import logging
from typing import Optional
import time

class IPChecker:
    """Service to fetch the current public IP address with fallback APIs."""
    
    def __init__(self, primary_api: str, secondary_api: str, tertiary_api: str, timeout: int = 10):
        self.apis = [primary_api, secondary_api, tertiary_api]
        self.timeout = timeout
        self.logger = logging.getLogger(__name__)
    
    def get_public_ip(self) -> Optional[str]:
        """
        Fetch the current public IP address using multiple APIs as fallbacks.
        
        Returns:
            str: The public IP address if successful, None otherwise
        """
        for i, api_url in enumerate(self.apis):
            try:
                self.logger.debug(f"Attempting to fetch IP from API {i+1}: {api_url}")
                response = requests.get(api_url, timeout=self.timeout)
                response.raise_for_status()
                
                ip_address = response.text.strip()
                
                # Basic validation for IPv4 address
                if self._is_valid_ipv4(ip_address):
                    self.logger.info(f"Successfully retrieved IP: {ip_address} from {api_url}")
                    return ip_address
                else:
                    self.logger.warning(f"Invalid IP format received from {api_url}: {ip_address}")
                    continue
                    
            except requests.RequestException as e:
                self.logger.warning(f"Failed to fetch IP from {api_url}: {str(e)}")
                continue
            except Exception as e:
                self.logger.error(f"Unexpected error with {api_url}: {str(e)}")
                continue
        
        self.logger.error("All IP checking APIs failed")
        return None
    
    def _is_valid_ipv4(self, ip: str) -> bool:
        """
        Basic IPv4 address validation.
        
        Args:
            ip (str): IP address string to validate
            
        Returns:
            bool: True if valid IPv4 format, False otherwise
        """
        try:
            parts = ip.split('.')
            if len(parts) != 4:
                return False
            
            for part in parts:
                num = int(part)
                if num < 0 or num > 255:
                    return False
                    
            return True
        except (ValueError, AttributeError):
            return False
    
    def get_ip_with_retry(self, max_retries: int = 3, retry_delay: int = 5) -> Optional[str]:
        """
        Get public IP with retry mechanism.
        
        Args:
            max_retries (int): Maximum number of retry attempts
            retry_delay (int): Delay between retries in seconds
            
        Returns:
            str: The public IP address if successful, None otherwise
        """
        for attempt in range(max_retries + 1):
            ip = self.get_public_ip()
            if ip:
                return ip
            
            if attempt < max_retries:
                self.logger.info(f"Retry attempt {attempt + 1}/{max_retries} in {retry_delay} seconds...")
                time.sleep(retry_delay)
        
        return None