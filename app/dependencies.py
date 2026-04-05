"""FastAPI dependency functions.

Used with Depends() in route handlers.
"""

from collections.abc import AsyncIterator

from fastapi import Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.db import get_db  # re-export for convenience

__all__ = ["get_db"]
