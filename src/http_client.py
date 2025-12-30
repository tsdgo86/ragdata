"""HTTP client for API requests."""
import httpx
from typing import Dict, Any, Optional
from loguru import logger

from src.config import settings


class HTTPClient:
    """HTTP client for making API requests."""
    
    def __init__(self):
        """Initialize HTTP client."""
        self.base_url = settings.api_base_url
        self.timeout = 30.0
    
    async def check_data_exists(self, file_id: str) -> Dict[str, Any]:
        """
        Check if data exists for a given file ID.
        
        Args:
            file_id: The file ID to check
            
        Returns:
            Dictionary with 'exists' boolean and optional 'data'
        """
        try:
            url = f"{self.base_url}{settings.api_check_endpoint}"
            params = {"fileId": file_id}
            
            async with httpx.AsyncClient(timeout=self.timeout) as client:
                response = await client.get(url, params=params)
                response.raise_for_status()
                
                data = response.json()
                result = {
                    "exists": data.get("exists", False),
                    "data": data.get("data")
                }
                
                logger.info(f"Checked data existence for file {file_id}: {result['exists']}")
                return result
                
        except httpx.HTTPError as e:
            logger.error(f"HTTP error checking data existence: {e}")
            return {"exists": False, "data": None, "error": str(e)}
        except Exception as e:
            logger.error(f"Error checking data existence: {e}")
            return {"exists": False, "data": None, "error": str(e)}

