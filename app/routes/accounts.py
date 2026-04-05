"""Accounts routes."""

from fastapi import APIRouter

router = APIRouter(tags=["accounts"])

@router.get("/")
async def list_accounts() -> dict:
    """List all linked accounts. (M2)"""
    return {"status": "not_implemented"}
