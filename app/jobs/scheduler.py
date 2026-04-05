"""APScheduler configuration.

The scheduler is started/stopped in the FastAPI lifespan (app/main.py).
Jobs are no-ops in M1 — they'll be implemented in later milestones.
"""

import logging

from apscheduler.schedulers.asyncio import AsyncIOScheduler
from apscheduler.triggers.cron import CronTrigger

logger = logging.getLogger(__name__)

scheduler = AsyncIOScheduler()


async def _job_sync_transactions() -> None:
    """Fetch new transactions from Plaid for all active items. (Implemented in M2)"""
    logger.info("sync_transactions job triggered (stub)")


async def _job_recompute_budget_views() -> None:
    """Recompute amount_spent on monthly_budgets from posted transactions. (Implemented in M4)"""
    logger.info("recompute_budget_views job triggered (stub)")


async def _job_refresh_google_sheet() -> None:
    """Push latest data to Google Sheets dashboard. (Implemented in M5)"""
    logger.info("refresh_google_sheet job triggered (stub)")


def register_jobs() -> None:
    """Register all background jobs with the scheduler."""
    scheduler.add_job(
        _job_sync_transactions,
        CronTrigger(hour="*/6"),
        id="sync_transactions",
        replace_existing=True,
        misfire_grace_time=300,
    )
    scheduler.add_job(
        _job_recompute_budget_views,
        CronTrigger(hour=0, minute=5),
        id="recompute_budget_views",
        replace_existing=True,
        misfire_grace_time=600,
    )
    scheduler.add_job(
        _job_refresh_google_sheet,
        CronTrigger(minute="*/30"),
        id="refresh_google_sheet",
        replace_existing=True,
        misfire_grace_time=120,
    )
    logger.info("Registered %d background jobs", len(scheduler.get_jobs()))
