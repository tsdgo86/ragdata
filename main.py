"""Main entry point for the workflow application."""
import asyncio
import sys
from loguru import logger
from src.workflow import WorkflowOrchestrator

# Configure logging
logger.add(
    "logs/workflow_{time}.log",
    rotation="1 day",
    retention="30 days",
    level="INFO"
)


async def run_workflow(file_id: str = None):
    """
    Run the document processing workflow.
    
    Args:
        file_id: Optional Google Drive file ID to process
    """
    logger.info("Starting workflow execution")
    
    orchestrator = WorkflowOrchestrator()
    result = await orchestrator.execute_workflow(file_id=file_id)
    
    if result["success"]:
        logger.info("Workflow completed successfully")
        print("\n✅ Workflow completed successfully!")
        print(f"Processed file: {result['steps'].get('file_download', {}).get('file_name', 'Unknown')}")
    else:
        logger.error("Workflow failed")
        print("\n❌ Workflow failed!")
        if result.get("errors"):
            print("Errors:")
            for error in result["errors"]:
                print(f"  - {error}")
    
    return result


def main():
    """Main function."""
    # Get file ID from command line argument if provided
    file_id = sys.argv[1] if len(sys.argv) > 1 else None
    
    if file_id:
        print(f"Processing file ID: {file_id}")
    else:
        print("No file ID provided. Watching for new files...")
        print("(In production, this would use webhooks or polling)")
    
    result = asyncio.run(run_workflow(file_id=file_id))
    sys.exit(0 if result["success"] else 1)


if __name__ == "__main__":
    main()

