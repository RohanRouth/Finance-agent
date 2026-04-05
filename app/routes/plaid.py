"""Plaid routes."""

from fastapi import APIRouter

router = APIRouter(tags=["plaid"])

@router.post("/link-token")
async def create_link_token() -> dict:
    """Create a Plaid Link token. (M2)"""
    return {"status": "not_implemented"}

@router.post("/exchange-public-token")
async def exchange_public_token() -> dict:
    """Exchange public token for access token. (M2)"""
    return {"status": "not_implemented"}

@router.post("/webhook")
async def plaid_webhook() -> dict:
    """Receive Plaid webhook events. (M2)"""
    return {"status": "not_implemented"}
