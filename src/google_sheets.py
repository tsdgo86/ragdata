"""Google Sheets integration for appending data."""
from typing import Dict, Any, List, Optional
from google.oauth2.credentials import Credentials
from googleapiclient.discovery import build
from google.auth.transport.requests import Request
from loguru import logger

from src.config import settings


class GoogleSheetsClient:
    """Client for Google Sheets operations."""
    
    def __init__(self):
        """Initialize Google Sheets client."""
        self.credentials = None
        self.service = None
        self._authenticate()
    
    def _authenticate(self):
        """Authenticate with Google Sheets API."""
        try:
            if settings.google_drive_refresh_token:
                # Reuse Google Drive credentials for Sheets
                creds = Credentials(
                    token=None,
                    refresh_token=settings.google_drive_refresh_token,
                    client_id=settings.google_drive_client_id,
                    client_secret=settings.google_drive_client_secret,
                    token_uri="https://oauth2.googleapis.com/token"
                )
                creds.refresh(Request())
                self.credentials = creds
                self.service = build('sheets', 'v4', credentials=creds)
                logger.info("Google Sheets authenticated successfully")
            else:
                logger.warning("Google Sheets credentials not configured")
        except Exception as e:
            logger.error(f"Failed to authenticate Google Sheets: {e}")
    
    def append_row(self, values: List[Any], sheet_id: Optional[str] = None) -> bool:
        """
        Append a row to Google Sheets.
        
        Args:
            values: List of values to append
            sheet_id: Optional sheet ID (uses config if not provided)
            
        Returns:
            True if successful, False otherwise
        """
        if not self.service:
            logger.error("Google Sheets service not initialized")
            return False
        
        try:
            spreadsheet_id = sheet_id or settings.google_sheets_id
            if not spreadsheet_id:
                logger.error("Google Sheets ID not configured")
                return False
            
            range_name = settings.google_sheets_range
            
            body = {
                'values': [values]
            }
            
            result = self.service.spreadsheets().values().append(
                spreadsheetId=spreadsheet_id,
                range=range_name,
                valueInputOption='RAW',
                insertDataOption='INSERT_ROWS',
                body=body
            ).execute()
            
            logger.info(f"Appended row to Google Sheets: {result.get('updates', {}).get('updatedCells', 0)} cells updated")
            return True
            
        except Exception as e:
            logger.error(f"Error appending row to Google Sheets: {e}")
            return False
    
    def convert_to_xls_format(self, data: Dict[str, Any]) -> List[Any]:
        """
        Convert data dictionary to XLS row format.
        
        Args:
            data: Data dictionary to convert
            
        Returns:
            List of values for a row
        """
        # Convert dict to list of values
        # This is a simple implementation - adjust based on your needs
        if isinstance(data, dict):
            return list(data.values())
        elif isinstance(data, list):
            return data
        else:
            return [str(data)]

