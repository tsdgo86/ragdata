"""Supabase client for vector storage."""
from typing import Dict, Any, Optional, List
from supabase import create_client, Client
from loguru import logger

from src.config import settings


class SupabaseVectorStore:
    """Client for Supabase vector storage operations."""
    
    def __init__(self):
        """Initialize Supabase client."""
        if not settings.supabase_url or not settings.supabase_key:
            logger.warning("Supabase credentials not configured")
            self.client = None
        else:
            try:
                self.client: Client = create_client(
                    settings.supabase_url,
                    settings.supabase_key
                )
                self.table_name = settings.supabase_table_name
                logger.info("Supabase client initialized")
            except Exception as e:
                logger.error(f"Failed to initialize Supabase client: {e}")
                self.client = None
    
    def embed_and_store_document(
        self,
        document: str,
        embeddings: List[float],
        metadata: Optional[Dict[str, Any]] = None
    ) -> bool:
        """
        Store document with embeddings in Supabase.
        
        Args:
            document: Document content
            embeddings: Embedding vector
            metadata: Additional metadata
            
        Returns:
            True if successful, False otherwise
        """
        if not self.client:
            logger.error("Supabase client not initialized")
            return False
        
        try:
            data = {
                "content": document,
                "embedding": embeddings,
                "metadata": metadata or {}
            }
            
            result = self.client.table(self.table_name).insert(data).execute()
            
            if result.data:
                logger.info(f"Successfully stored document in Supabase")
                return True
            else:
                logger.error("Failed to store document - no data returned")
                return False
                
        except Exception as e:
            logger.error(f"Error storing document in Supabase: {e}")
            return False
    
    def upsert_document(
        self,
        document: str,
        embeddings: List[float],
        metadata: Optional[Dict[str, Any]] = None,
        document_id: Optional[str] = None
    ) -> bool:
        """
        Upsert (insert or update) document with embeddings.
        
        Args:
            document: Document content
            embeddings: Embedding vector
            metadata: Additional metadata
            document_id: Optional document ID for update
            
        Returns:
            True if successful, False otherwise
        """
        if not self.client:
            logger.error("Supabase client not initialized")
            return False
        
        try:
            data = {
                "content": document,
                "embedding": embeddings,
                "metadata": metadata or {}
            }
            
            if document_id:
                data["id"] = document_id
                result = self.client.table(self.table_name).upsert(data).execute()
            else:
                result = self.client.table(self.table_name).insert(data).execute()
            
            if result.data:
                logger.info(f"Successfully upserted document in Supabase")
                return True
            else:
                logger.error("Failed to upsert document - no data returned")
                return False
                
        except Exception as e:
            logger.error(f"Error upserting document in Supabase: {e}")
            return False

