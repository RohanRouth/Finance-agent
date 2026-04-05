"""Sheets routes."""

from fastapi import APIRouter

router = APIRouter(tags=["sheets"])

@router.post("/refresh")
async def refresh_sheets() -> dict:
    """Push latest data to Google Sheets. (M5)"""
    return {"status": "not_implemented"}

@router.get("/status")
async def sheets_status() -> dict:
    """Get last sheet refresh status. (M5)"""
    return {"status": "not_implemented"}
