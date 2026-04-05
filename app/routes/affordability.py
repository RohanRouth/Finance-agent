"""Affordability routes."""

from fastapi import APIRouter

router = APIRouter(tags=["affordability"])

@router.post("/check")
async def check_affordability() -> dict:
    """Check if a purchase is affordable. (M6)"""
    return {"status": "not_implemented"}
