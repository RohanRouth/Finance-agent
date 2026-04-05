"""Summary routes."""

from fastapi import APIRouter

router = APIRouter(tags=["summary"])

@router.get("/month")
async def month_summary() -> dict:
    """Current month budget summary. (M4)"""
    return {"status": "not_implemented"}

@router.get("/overview")
async def overview() -> dict:
    """High-level financial overview. (M4)"""
    return {"status": "not_implemented"}

@router.get("/category/{category_name}")
async def category_summary() -> dict:
    """Summary for a specific category. (M4)"""
    return {"status": "not_implemented"}
