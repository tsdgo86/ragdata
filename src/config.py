"""Configuration management for the workflow."""
import os
from typing import Optional
from pydantic_settings import BaseSettings
from dotenv import load_dotenv

load_dotenv()


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""
    
    # Google Drive API
    google_drive_client_id: Optional[str] = os.getenv("GOOGLE_DRIVE_CLIENT_ID")
    google_drive_client_secret: Optional[str] = os.getenv("GOOGLE_DRIVE_CLIENT_SECRET")
    google_drive_refresh_token: Optional[str] = os.getenv("GOOGLE_DRIVE_REFRESH_TOKEN")
    
    # Supabase
    supabase_url: Optional[str] = os.getenv("SUPABASE_URL")
    supabase_key: Optional[str] = os.getenv("SUPABASE_KEY")
    supabase_table_name: str = os.getenv("SUPABASE_TABLE_NAME", "documents")
    
    # OpenAI
    openai_api_key: Optional[str] = os.getenv("OPENAI_API_KEY")
    openai_model: str = os.getenv("OPENAI_MODEL", "text-embedding-3-small")
    openai_summary_model: str = os.getenv("OPENAI_SUMMARY_MODEL", "gpt-4-turbo-preview")
    
    # HTTP Request Configuration
    api_base_url: str = os.getenv("API_BASE_URL", "https://api.example.com")
    api_check_endpoint: str = os.getenv("API_CHECK_ENDPOINT", "/check-data")
    
    # Google Sheets
    google_sheets_id: Optional[str] = os.getenv("GOOGLE_SHEETS_ID")
    google_sheets_range: str = os.getenv("GOOGLE_SHEETS_RANGE", "A:Z")
    
    class Config:
        env_file = ".env"
        case_sensitive = False


settings = Settings()

