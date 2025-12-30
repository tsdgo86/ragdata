"""Main workflow orchestrator."""
import asyncio
from typing import Dict, Any, Optional
from datetime import datetime
from loguru import logger

from src.config import settings
from src.google_drive import GoogleDriveClient
from src.http_client import HTTPClient
from src.extractors import ExtractorFactory
from src.openai_client import OpenAIClient
from src.supabase_client import SupabaseVectorStore
from src.google_sheets import GoogleSheetsClient


class WorkflowOrchestrator:
    """Orchestrates the document processing workflow."""
    
    def __init__(self):
        """Initialize workflow orchestrator."""
        self.google_drive = GoogleDriveClient()
        self.http_client = HTTPClient()
        self.openai_client = OpenAIClient()
        self.supabase_store = SupabaseVectorStore()
        self.google_sheets = GoogleSheetsClient()
        logger.info("Workflow orchestrator initialized")
    
    async def execute_workflow(self, file_id: Optional[str] = None) -> Dict[str, Any]:
        """
        Execute the complete workflow.
        
        Args:
            file_id: Optional file ID to process (if None, watches for new files)
            
        Returns:
            Workflow execution result
        """
        result = {
            "success": False,
            "steps": {},
            "errors": []
        }
        
        try:
            # Step 1: Get file from Google Drive (or watch for new file)
            logger.info("Step 1: Getting file from Google Drive")
            if file_id:
                file_data = self.google_drive.download_file(file_id)
            else:
                # Watch for file creation (in production, this would be a webhook)
                file_data = self.google_drive.watch_file_created()
            
            if not file_data:
                result["errors"].append("No file data available")
                return result
            
            result["steps"]["file_download"] = {
                "success": True,
                "file_id": file_data.get("id"),
                "file_name": file_data.get("name")
            }
            
            # Step 2: HTTP Request to check if data exists
            logger.info("Step 2: Checking if data exists")
            check_result = await self.http_client.check_data_exists(file_data.get("id"))
            result["steps"]["data_check"] = check_result
            
            # Step 3: Conditional logic (if exists)
            logger.info("Step 3: Processing conditional logic")
            data_exists = check_result.get("exists", False)
            existing_data = check_result.get("data")
            
            # Step 4: Merge/Combine (both true and false paths merge)
            # In this implementation, we continue regardless
            
            # Step 5: Switch based on file type
            logger.info("Step 5: Switching based on file type")
            mime_type = file_data.get("mimeType", "")
            extractor = ExtractorFactory.get_extractor(mime_type)
            
            if not extractor:
                result["errors"].append(f"Unsupported file type: {mime_type}")
                return result
            
            # Step 6: Extract from file
            logger.info("Step 6: Extracting content from file")
            extracted_data = extractor.extract(
                file_data.get("content", b""),
                {
                    "id": file_data.get("id"),
                    "name": file_data.get("name"),
                    "mimeType": mime_type,
                    "size": file_data.get("size"),
                    "createdTime": file_data.get("createdTime")
                }
            )
            
            if not extracted_data:
                result["errors"].append("Failed to extract data from file")
                return result
            
            result["steps"]["extraction"] = {
                "success": True,
                "type": extracted_data.get("type")
            }
            
            # Step 7: Aggregate extracted data
            logger.info("Step 7: Aggregating extracted data")
            aggregated_content = self._aggregate_data(extracted_data)
            result["steps"]["aggregation"] = {
                "success": True,
                "content_length": len(str(aggregated_content))
            }
            
            # Step 8: Summarize
            logger.info("Step 8: Summarizing content")
            summary = self.openai_client.summarize(str(aggregated_content))
            if summary:
                result["steps"]["summarization"] = {
                    "success": True,
                    "summary_length": len(summary)
                }
            else:
                result["steps"]["summarization"] = {
                    "success": False,
                    "error": "Failed to generate summary"
                }
            
            # Step 9: Create embeddings and store in Supabase
            logger.info("Step 9: Creating embeddings and storing in Supabase")
            document_text = summary or str(aggregated_content)
            embeddings = self.openai_client.create_embeddings(document_text)
            
            if embeddings:
                store_success = self.supabase_store.embed_and_store_document(
                    document=document_text,
                    embeddings=embeddings,
                    metadata={
                        "file_id": file_data.get("id"),
                        "file_name": file_data.get("name"),
                        "file_type": extracted_data.get("type"),
                        "summary": summary,
                        "processed_at": datetime.utcnow().isoformat()
                    }
                )
                result["steps"]["vector_store"] = {
                    "success": store_success
                }
            else:
                result["steps"]["vector_store"] = {
                    "success": False,
                    "error": "Failed to create embeddings"
                }
            
            # Step 10: Alternative path for XLSX files
            if extracted_data.get("type") == "xlsx":
                logger.info("Step 10: Processing XLSX alternative path")
                await self._process_xlsx_alternative_path(extracted_data, file_data)
                result["steps"]["xlsx_alternative"] = {
                    "success": True
                }
            
            result["success"] = True
            logger.info("Workflow completed successfully")
            
        except Exception as e:
            logger.error(f"Workflow error: {e}")
            result["errors"].append(str(e))
            result["success"] = False
        
        return result
    
    def _aggregate_data(self, extracted_data: Dict[str, Any]) -> str:
        """
        Aggregate extracted data into a single string.
        
        Args:
            extracted_data: Extracted data dictionary
            
        Returns:
            Aggregated content as string
        """
        data = extracted_data.get("data", {})
        file_type = extracted_data.get("type")
        
        if file_type == "csv":
            # Convert CSV rows to text
            rows = data.get("rows", [])
            return "\n".join([str(row) for row in rows])
        
        elif file_type == "pdf":
            # PDF text is already aggregated
            return data.get("text", "")
        
        elif file_type == "xlsx":
            # Aggregate all sheets
            sheets_data = data
            aggregated = []
            for sheet_name, sheet_info in sheets_data.items():
                aggregated.append(f"Sheet: {sheet_name}")
                rows = sheet_info.get("rows", [])
                aggregated.extend([str(row) for row in rows])
            return "\n".join(aggregated)
        
        return str(data)
    
    async def _process_xlsx_alternative_path(
        self,
        extracted_data: Dict[str, Any],
        file_data: Dict[str, Any]
    ):
        """
        Process XLSX file through alternative path:
        Convert to XLS -> Edit Fields -> Append to Sheet
        
        Args:
            extracted_data: Extracted XLSX data
            file_data: Original file metadata
        """
        try:
            # Step 1: Convert to XLS format (in this case, prepare data)
            logger.info("Converting XLSX data to XLS format")
            xls_data = self.google_sheets.convert_to_xls_format(extracted_data.get("data", {}))
            
            # Step 2: Edit fields (add metadata)
            logger.info("Editing fields")
            edited_data = xls_data.copy()
            edited_data.extend([
                "processed",
                "true",
                "timestamp",
                datetime.utcnow().isoformat()
            ])
            
            # Step 3: Append to sheet
            logger.info("Appending to Google Sheets")
            success = self.google_sheets.append_row(edited_data)
            
            if success:
                logger.info("Successfully appended XLSX data to Google Sheets")
            else:
                logger.error("Failed to append XLSX data to Google Sheets")
                
        except Exception as e:
            logger.error(f"Error in XLSX alternative path: {e}")


async def main():
    """Main entry point for workflow execution."""
    orchestrator = WorkflowOrchestrator()
    
    # Example: Execute workflow with a specific file ID
    # In production, this would be triggered by webhook or scheduled task
    result = await orchestrator.execute_workflow(file_id=None)
    
    print("Workflow Result:")
    print(f"Success: {result['success']}")
    print(f"Steps: {result['steps']}")
    if result['errors']:
        print(f"Errors: {result['errors']}")


if __name__ == "__main__":
    asyncio.run(main())

