"""OpenAI client for embeddings and summarization."""
from typing import List, Dict, Any, Optional
from openai import OpenAI
from loguru import logger

from src.config import settings


class OpenAIClient:
    """Client for OpenAI API operations."""
    
    def __init__(self):
        """Initialize OpenAI client."""
        if not settings.openai_api_key:
            logger.warning("OpenAI API key not configured")
            self.client = None
        else:
            self.client = OpenAI(api_key=settings.openai_api_key)
            logger.info("OpenAI client initialized")
    
    def create_embeddings(self, text: str) -> Optional[List[float]]:
        """
        Create embeddings for text.
        
        Args:
            text: Text to embed
            
        Returns:
            Embedding vector or None
        """
        if not self.client:
            logger.error("OpenAI client not initialized")
            return None
        
        try:
            # Truncate text if too long (OpenAI has token limits)
            max_chars = 8000  # Approximate token limit
            if len(text) > max_chars:
                text = text[:max_chars]
            
            response = self.client.embeddings.create(
                model=settings.openai_model,
                input=text
            )
            
            embedding = response.data[0].embedding
            logger.info(f"Created embedding with {len(embedding)} dimensions")
            return embedding
            
        except Exception as e:
            logger.error(f"Error creating embeddings: {e}")
            return None
    
    def summarize(self, content: str, max_tokens: int = 500) -> Optional[str]:
        """
        Summarize content using OpenAI.
        
        Args:
            content: Content to summarize
            max_tokens: Maximum tokens for summary
            
        Returns:
            Summary text or None
        """
        if not self.client:
            logger.error("OpenAI client not initialized")
            return None
        
        try:
            # Prepare content for summarization
            if isinstance(content, dict):
                # Convert dict to readable text
                import json
                content = json.dumps(content, indent=2)
            
            # Truncate if too long
            max_input_chars = 100000  # Approximate limit
            if len(content) > max_input_chars:
                content = content[:max_input_chars]
            
            response = self.client.chat.completions.create(
                model=settings.openai_summary_model,
                messages=[
                    {
                        "role": "system",
                        "content": "You are a helpful assistant that summarizes documents concisely."
                    },
                    {
                        "role": "user",
                        "content": f"Please summarize the following content:\n\n{content}"
                    }
                ],
                max_tokens=max_tokens,
                temperature=0.3
            )
            
            summary = response.choices[0].message.content
            logger.info(f"Generated summary with {len(summary)} characters")
            return summary
            
        except Exception as e:
            logger.error(f"Error generating summary: {e}")
            return None

