#!/usr/bin/env python3
"""Seed sample monthly budgets for the current month.

Uses typical household amounts as starting points — adjust in the app.
Safe to run multiple times — uses INSERT ... ON CONFLICT DO NOTHING.
Run from the project root: python scripts/seed_sample_budgets.py
"""

import asyncio
import os
import sys
from decimal import Decimal

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine

from app.config import get_settings
from app.utils.dates import current_year_month

# fmt: off
# (category_name, monthly_budget_amount)
SAMPLE_BUDGETS: list[tuple[str, Decimal]] = [
    ("Rent",            Decimal("2500.00")),
    ("Utilities",       Decimal("150.00")),
    ("Internet",        Decimal("80.00")),
    ("Groceries",       Decimal("600.00")),
    ("Dining",          Decimal("300.00")),
    ("Coffee",          Decimal("80.00")),
    ("Delivery",        Decimal("100.00")),
    ("Gas",             Decimal("120.00")),
    ("Rideshare",       Decimal("60.00")),
    ("Car Insurance",   Decimal("180.00")),
    ("Health Insurance",Decimal("400.00")),
    ("Pharmacy",        Decimal("50.00")),
    ("Gym",             Decimal("80.00")),
    ("Streaming",       Decimal("50.00")),
    ("Software",        Decimal("30.00")),
    ("Shopping",        Decimal("200.00")),
    ("Personal Care",   Decimal("100.00")),
    ("Entertainment",   Decimal("150.00")),
    ("Travel",          Decimal("200.00")),
    ("Savings",         Decimal("500.00")),
]
# fmt: on


async def seed(db: AsyncSession) -> None:
    year_month = current_year_month()
    print(f"Seeding budgets for {year_month}...")

    insert_sql = text(
        """
        INSERT INTO monthly_budgets
            (year_month, category_id, amount_budgeted, amount_spent, created_at, updated_at)
        SELECT
            :year_month,
            c.id,
            :amount_budgeted,
            0.00,
            NOW(),
            NOW()
        FROM categories c
        WHERE c.name = :category_name
        ON CONFLICT (year_month, category_id) DO NOTHING
        """
    )

    seeded = 0
    for category_name, amount in SAMPLE_BUDGETS:
        result = await db.execute(
            insert_sql,
            {
                "year_month": year_month,
                "amount_budgeted": str(amount),
                "category_name": category_name,
            },
        )
        seeded += result.rowcount

    await db.commit()
    print(f"Inserted {seeded} new budget rows for {year_month} (skipped existing).")


async def main() -> None:
    settings = get_settings()
    engine = create_async_engine(settings.database_url)
    session_factory = async_sessionmaker(engine, expire_on_commit=False)
    async with session_factory() as session:
        await seed(session)
    await engine.dispose()


if __name__ == "__main__":
    asyncio.run(main())
