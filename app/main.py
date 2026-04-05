"""FastAPI application entry point.

Registers all routers, configures lifespan (APScheduler start/stop),
and exposes the /health endpoint.
"""

from contextlib import asynccontextmanager
from collections.abc import AsyncIterator

from fastapi import Depends, FastAPI
from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession

from app.config import get_settings
from app.db import get_db
from app.jobs.scheduler import register_jobs, scheduler
from app.routes import (
    accounts,
    affordability,
    budgets,
    categories,
    goals,
    plaid,
    sheets,
    summary,
    transactions,
    whatsapp,
)

settings = get_settings()


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncIterator[None]:
    """Manage startup and shutdown of background services."""
    register_jobs()
    scheduler.start()
    yield
    scheduler.shutdown(wait=False)


app = FastAPI(
    title="Finance Automation API",
    description="Personal finance automation for a two-person household.",
    version="0.1.0",
    lifespan=lifespan,
)

# ── Routes ───────────────────────────────────────────────────────────────────

API_PREFIX = "/api"

app.include_router(plaid.router,          prefix=f"{API_PREFIX}/plaid")
app.include_router(accounts.router,       prefix=f"{API_PREFIX}/accounts")
app.include_router(transactions.router,   prefix=f"{API_PREFIX}/transactions")
app.include_router(budgets.router,        prefix=f"{API_PREFIX}/budgets")
app.include_router(goals.router,          prefix=f"{API_PREFIX}/goals")
app.include_router(categories.router,     prefix=f"{API_PREFIX}/categories")
app.include_router(summary.router,        prefix=f"{API_PREFIX}/summary")
app.include_router(affordability.router,  prefix=f"{API_PREFIX}/affordability")
app.include_router(sheets.router,         prefix=f"{API_PREFIX}/sheets")
app.include_router(whatsapp.router,       prefix=f"{API_PREFIX}/whatsapp")


# ── Health endpoint ───────────────────────────────────────────────────────────

@app.get("/health", tags=["system"])
async def health(db: AsyncSession = Depends(get_db)) -> dict:
    """Check that the API and database are reachable."""
    await db.execute(text("SELECT 1"))
    return {"status": "ok", "db": "connected"}


@app.get("/", tags=["system"])
async def root() -> dict:
    return {"message": "Finance Automation API", "docs": "/docs"}
