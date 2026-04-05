"""Categories routes."""

from fastapi import APIRouter

router = APIRouter(tags=["categories"])

@router.get("/")
async def list_categories() -> dict:
    """List all categories. (M3)"""
    return {"status": "not_implemented"}

@router.post("/reclassify")
async def reclassify() -> dict:
    """Bulk reclassify transactions. (M3)"""
    return {"status": "not_implemented"}

@router.post("/rules")
async def create_rule() -> dict:
    """Create a categorization rule. (M3)"""
    return {"status": "not_implemented"}

@router.get("/rules")
async def list_rules() -> dict:
    """List categorization rules. (M3)"""
    return {"status": "not_implemented"}
