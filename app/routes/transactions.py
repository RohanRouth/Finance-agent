"""Transactions routes."""

from fastapi import APIRouter

router = APIRouter(tags=["transactions"])

@router.get("/")
async def list_transactions() -> dict:
    """List transactions with filters. (M3)"""
    return {"status": "not_implemented"}

@router.patch("/{transaction_id}/category")
async def update_category() -> dict:
    """Manually override a transaction category. (M3)"""
    return {"status": "not_implemented"}
