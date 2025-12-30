"""Example usage of the workflow."""
import asyncio
from src.workflow import WorkflowOrchestrator


async def example_process_file():
    """Example: Process a specific file."""
    orchestrator = WorkflowOrchestrator()
    
    # Replace with your actual Google Drive file ID
    file_id = "your_file_id_here"
    
    result = await orchestrator.execute_workflow(file_id=file_id)
    
    print("Workflow Result:")
    print(f"Success: {result['success']}")
    print(f"\nSteps completed:")
    for step_name, step_result in result.get('steps', {}).items():
        print(f"  - {step_name}: {step_result.get('success', 'N/A')}")
    
    if result.get('errors'):
        print(f"\nErrors: {result['errors']}")


async def example_watch_for_files():
    """Example: Watch for new files (polling example)."""
    orchestrator = WorkflowOrchestrator()
    
    print("Watching for new files...")
    print("(In production, use webhooks instead of polling)")
    
    # This is a placeholder - in production, use webhooks
    # For now, this would need to be implemented with polling
    # or integrated with Google Drive webhooks
    
    while True:
        file_data = orchestrator.google_drive.watch_file_created()
        if file_data:
            result = await orchestrator.execute_workflow(file_id=file_data.get('id'))
            print(f"Processed file: {file_data.get('name')}")
        
        # Wait before checking again
        await asyncio.sleep(60)  # Check every minute


if __name__ == "__main__":
    # Example 1: Process a specific file
    print("Example 1: Process specific file")
    print("=" * 50)
    # Uncomment and provide file ID:
    # asyncio.run(example_process_file())
    
    # Example 2: Watch for new files
    print("\nExample 2: Watch for new files")
    print("=" * 50)
    print("(This requires webhook setup in production)")
    # asyncio.run(example_watch_for_files())

