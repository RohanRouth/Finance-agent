"""Budgets routes."""

from fastapi import APIRouter

router = APIRouter(tags=["budgets"])

@router.get("/current")
async def get_current_budgets() -> dict:
    """Get this month budgets with actual spending. (M4)"""
    return {"status": "not_implemented"}

@router.put("/current")
async def update_current_budgets() -> dict:
    """Update budget amounts for this month. (M4)"""
    return {"status": "not_implemented"}
