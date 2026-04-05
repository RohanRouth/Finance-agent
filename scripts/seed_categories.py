#!/usr/bin/env python3
"""Seed the categories table with a standard household budget taxonomy.

Safe to run multiple times — uses INSERT ... ON CONFLICT DO NOTHING.
Run from the project root: python scripts/seed_categories.py
"""

import asyncio
import os
import sys

# Add project root to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine

from app.config import get_settings

# fmt: off
# Two-level category tree.
# (name, parent_name, is_discretionary)
# is_discretionary=False means it's a fixed obligation (rent, insurance, etc.)
CATEGORIES = [
    # Housing (fixed)
    ("Housing",         None,       False),
    ("Rent",            "Housing",  False),
    ("Mortgage",        "Housing",  False),
    ("Utilities",       "Housing",  False),
    ("Internet",        "Housing",  False),
    ("Home Insurance",  "Housing",  False),
    ("Home Supplies",   "Housing",  True),
    ("Furniture",       "Housing",  True),

    # Food
    ("Food",            None,       True),
    ("Groceries",       "Food",     True),
    ("Dining",          "Food",     True),
    ("Coffee",          "Food",     True),
    ("Alcohol",         "Food",     True),
    ("Delivery",        "Food",     True),

    # Transport
    ("Transport",       None,       False),
    ("Gas",             "Transport", True),
    ("Parking",         "Transport", True),
    ("Public Transit",  "Transport", True),
    ("Rideshare",       "Transport", True),
    ("Car Insurance",   "Transport", False),
    ("Car Payment",     "Transport", False),
    ("Car Maintenance", "Transport", True),

    # Health
    ("Health",          None,       False),
    ("Health Insurance","Health",   False),
    ("Medical",         "Health",   False),
    ("Pharmacy",        "Health",   True),
    ("Dental",          "Health",   False),
    ("Vision",          "Health",   False),
    ("Gym",             "Health",   True),
    ("Mental Health",   "Health",   True),

    # Subscriptions
    ("Subscriptions",   None,       True),
    ("Streaming",       "Subscriptions", True),
    ("Software",        "Subscriptions", True),
    ("News",            "Subscriptions", True),
    ("Music",           "Subscriptions", True),

    # Shopping
    ("Shopping",        None,       True),
    ("Clothing",        "Shopping", True),
    ("Electronics",     "Shopping", True),
    ("Amazon",          "Shopping", True),

    # Personal
    ("Personal",        None,       True),
    ("Personal Care",   "Personal", True),
    ("Haircut",         "Personal", True),

    # Entertainment
    ("Entertainment",   None,       True),
    ("Activities",      "Entertainment", True),
    ("Events",          "Entertainment", True),
    ("Hobbies",         "Entertainment", True),

    # Travel
    ("Travel",          None,       True),
    ("Flights",         "Travel",   True),
    ("Hotels",          "Travel",   True),
    ("Vacation",        "Travel",   True),

    # Finance
    ("Finance",         None,       False),
    ("Savings",         "Finance",  False),
    ("Investments",     "Finance",  False),
    ("Fees & Interest", "Finance",  False),

    # Gifts & Giving
    ("Giving",          None,       True),
    ("Gifts",           "Giving",   True),
    ("Donations",       "Giving",   True),

    # Income / Transfers (excluded from budget by default)
    ("Income",          None,       False),
    ("Transfer",        None,       False),

    # Catch-all
    ("Uncategorized",   None,       True),
]
# fmt: on


async def seed(db: AsyncSession) -> None:
    insert_sql = text(
        """
        INSERT INTO categories (name, parent_name, is_discretionary, created_at, updated_at)
        VALUES (:name, :parent_name, :is_discretionary, NOW(), NOW())
        ON CONFLICT (name) DO NOTHING
        """
    )
    for name, parent_name, is_discretionary in CATEGORIES:
        await db.execute(
            insert_sql,
            {"name": name, "parent_name": parent_name, "is_discretionary": is_discretionary},
        )
    await db.commit()

    count_result = await db.execute(text("SELECT COUNT(*) FROM categories"))
    count = count_result.scalar()
    print(f"Categories table now has {count} rows ({len(CATEGORIES)} seeded in this run).")


async def main() -> None:
    settings = get_settings()
    engine = create_async_engine(settings.database_url)
    session_factory = async_sessionmaker(engine, expire_on_commit=False)
    async with session_factory() as session:
        await seed(session)
    await engine.dispose()


if __name__ == "__main__":
    asyncio.run(main())
