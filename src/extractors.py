"""File extractors for different file types."""
import io
import pandas as pd
import PyPDF2
import pdfplumber
from typing import Dict, Any, Optional, List
from loguru import logger


class BaseExtractor:
    """Base class for file extractors."""
    
    def extract(self, file_content: bytes, metadata: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        """
        Extract content from file.
        
        Args:
            file_content: Raw file content as bytes
            metadata: File metadata
            
        Returns:
            Extracted data dictionary
        """
        raise NotImplementedError


class CSVExtractor(BaseExtractor):
    """Extractor for CSV files."""
    
    def extract(self, file_content: bytes, metadata: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        """Extract data from CSV file."""
        try:
            file_stream = io.BytesIO(file_content)
            df = pd.read_csv(file_stream)
            
            # Convert DataFrame to dictionary
            data = {
                "rows": df.to_dict('records'),
                "columns": df.columns.tolist(),
                "row_count": len(df),
                "column_count": len(df.columns)
            }
            
            logger.info(f"Extracted {len(df)} rows from CSV file")
            return {
                "type": "csv",
                "data": data,
                "metadata": metadata
            }
        except Exception as e:
            logger.error(f"Error extracting CSV: {e}")
            return None


class PDFExtractor(BaseExtractor):
    """Extractor for PDF files."""
    
    def extract(self, file_content: bytes, metadata: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        """Extract text from PDF file."""
        try:
            file_stream = io.BytesIO(file_content)
            text_content = []
            
            # Try using pdfplumber first (better for complex PDFs)
            try:
                with pdfplumber.open(file_stream) as pdf:
                    for page in pdf.pages:
                        text = page.extract_text()
                        if text:
                            text_content.append(text)
            except:
                # Fallback to PyPDF2
                file_stream.seek(0)
                pdf_reader = PyPDF2.PdfReader(file_stream)
                for page in pdf_reader.pages:
                    text = page.extract_text()
                    if text:
                        text_content.append(text)
            
            full_text = "\n".join(text_content)
            
            logger.info(f"Extracted {len(full_text)} characters from PDF")
            return {
                "type": "pdf",
                "data": {
                    "text": full_text,
                    "page_count": len(text_content)
                },
                "metadata": metadata
            }
        except Exception as e:
            logger.error(f"Error extracting PDF: {e}")
            return None


class XLSXExtractor(BaseExtractor):
    """Extractor for XLSX files."""
    
    def extract(self, file_content: bytes, metadata: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        """Extract data from XLSX file."""
        try:
            file_stream = io.BytesIO(file_content)
            excel_file = pd.ExcelFile(file_stream)
            
            sheets_data = {}
            for sheet_name in excel_file.sheet_names:
                df = pd.read_excel(excel_file, sheet_name=sheet_name)
                sheets_data[sheet_name] = {
                    "rows": df.to_dict('records'),
                    "columns": df.columns.tolist(),
                    "row_count": len(df),
                    "column_count": len(df.columns)
                }
            
            logger.info(f"Extracted data from {len(sheets_data)} sheets in XLSX file")
            return {
                "type": "xlsx",
                "data": sheets_data,
                "metadata": metadata
            }
        except Exception as e:
            logger.error(f"Error extracting XLSX: {e}")
            return None


class ExtractorFactory:
    """Factory for creating appropriate extractors."""
    
    _extractors = {
        "text/csv": CSVExtractor(),
        "application/vnd.ms-excel": CSVExtractor(),  # Some CSV files have this MIME type
        "application/pdf": PDFExtractor(),
        "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet": XLSXExtractor(),
    }
    
    @classmethod
    def get_extractor(cls, mime_type: str) -> Optional[BaseExtractor]:
        """
        Get appropriate extractor for MIME type.
        
        Args:
            mime_type: File MIME type
            
        Returns:
            Extractor instance or None
        """
        # Check exact match first
        if mime_type in cls._extractors:
            return cls._extractors[mime_type]
        
        # Check partial matches
        for mime, extractor in cls._extractors.items():
            if mime_type and mime in mime_type or mime_type and mime_type in mime:
                return extractor
        
        # Check by file extension in MIME type
        if "csv" in mime_type.lower():
            return cls._extractors["text/csv"]
        elif "pdf" in mime_type.lower():
            return cls._extractors["application/pdf"]
        elif "spreadsheet" in mime_type.lower() or "excel" in mime_type.lower():
            return cls._extractors["application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"]
        
        logger.warning(f"No extractor found for MIME type: {mime_type}")
        return None

