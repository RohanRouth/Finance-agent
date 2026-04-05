"""Whatsapp routes."""

from fastapi import APIRouter

router = APIRouter(tags=["whatsapp"])

@router.post("/webhook")
async def whatsapp_webhook() -> dict:
    """Receive WhatsApp messages via Twilio. (M8)"""
    return {"status": "not_implemented"}
