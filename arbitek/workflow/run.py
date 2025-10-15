"""Workflow execution runner"""

import asyncio
import argparse
import uuid
from datetime import datetime

from .graph import compile_workflow
from .state import create_initial_state
from ..config import settings
from ..db_clients.redis_client import RedisClient
import structlog

logger = structlog.get_logger()


async def run_workflow(
    task_type: str,
    input_data: dict,
    user_id: str = None,
    session_id: str = None
) -> dict:
    """
    Execute the LangGraph workflow
    
    Args:
        task_type: Type of task to execute
        input_data: Input data for the workflow
        user_id: Optional user identifier
        session_id: Optional session identifier
    
    Returns:
        Workflow result dictionary
    """
    # Generate task ID
    task_id = str(uuid.uuid4())
    
    logger.info(
        "workflow.start",
        task_id=task_id,
        task_type=task_type,
        user_id=user_id
    )
    
    # Create initial state
    initial_state = create_initial_state(
        task_id=task_id,
        task_type=task_type,
        input_data=input_data,
        user_id=user_id,
        session_id=session_id
    )
    
    # Store initial state in Redis
    redis_client = RedisClient()
    await redis_client.store_workflow_state(task_id, initial_state)
    
    # Compile and run workflow
    workflow = compile_workflow()
    
    try:
        # Execute the workflow
        final_state = await workflow.ainvoke(initial_state)
        
        # Store final state in Redis
        await redis_client.store_workflow_state(task_id, final_state)
        
        logger.info(
            "workflow.complete",
            task_id=task_id,
            status=final_state["status"],
            duration=final_state.get("result", {}).get("total_duration_seconds")
        )
        
        return final_state["result"]
        
    except Exception as e:
        logger.error("workflow.error", task_id=task_id, error=str(e))
        
        error_result = {
            "task_id": task_id,
            "status": "failed",
            "error": str(e),
            "timestamp": datetime.utcnow().isoformat()
        }
        
        return error_result


async def main():
    """CLI entry point for testing workflows"""
    parser = argparse.ArgumentParser(description="Run Arbitek workflow")
    parser.add_argument(
        "--task",
        type=str,
        required=True,
        help="Task type to execute"
    )
    parser.add_argument(
        "--user-id",
        type=str,
        help="User ID"
    )
    parser.add_argument(
        "--amount",
        type=float,
        help="Transaction amount (for testing)"
    )
    
    args = parser.parse_args()
    
    # Prepare test input data
    input_data = {
        "type": args.task,
        "timestamp": datetime.utcnow().isoformat()
    }
    
    if args.amount:
        input_data["amount"] = args.amount
    
    # Run workflow
    result = await run_workflow(
        task_type=args.task,
        input_data=input_data,
        user_id=args.user_id
    )
    
    print("\n=== Workflow Result ===")
    print(f"Task ID: {result['task_id']}")
    print(f"Status: {result['status']}")
    print(f"Risk Level: {result['risk_assessment']['level']}")
    print(f"Compliance Status: {result['compliance']['status']}")
    print(f"Duration: {result['total_duration_seconds']:.2f}s")
    
    if result.get("errors"):
        print("\nErrors:")
        for error in result["errors"]:
            print(f"  - {error['node']}: {error['error']}")


if __name__ == "__main__":
    asyncio.run(main())
