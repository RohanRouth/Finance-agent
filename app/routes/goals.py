"""Goals routes."""

from fastapi import APIRouter

router = APIRouter(tags=["goals"])

@router.get("/")
async def list_goals() -> dict:
    """List savings goals. (M4)"""
    return {"status": "not_implemented"}

@router.post("/")
async def create_goal() -> dict:
    """Create a new savings goal. (M4)"""
    return {"status": "not_implemented"}

@router.put("/{goal_id}")
async def update_goal() -> dict:
    """Update a savings goal. (M4)"""
    return {"status": "not_implemented"}
