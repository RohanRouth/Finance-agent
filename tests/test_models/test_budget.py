"""Tests for the MonthlyBudget model."""

from decimal import Decimal

import pytest
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.budget import MonthlyBudget
from app.models.category import Category
from app.utils.dates import current_year_month


async def _make_category(db: AsyncSession, name: str = "Groceries") -> Category:
    category = Category(name=name, is_discretionary=True)
    db.add(category)
    await db.flush()
    return category


async def test_budget_creation(db: AsyncSession) -> None:
    """MonthlyBudget should be created with correct fields."""
    category = await _make_category(db)
    budget = MonthlyBudget(
        year_month="2026-04",
        category_id=category.id,
        amount_budgeted=Decimal("600.00"),
    )
    db.add(budget)
    await db.commit()

    assert budget.id is not None
    assert budget.year_month == "2026-04"
    assert budget.amount_budgeted == Decimal("600.00")
    assert budget.amount_spent == Decimal("0.00")


async def test_budget_year_month_format(db: AsyncSession) -> None:
    """year_month must follow YYYY-MM format (7 characters)."""
    category = await _make_category(db, name="Dining")
    year_month = current_year_month()

    assert len(year_month) == 7
    assert year_month[4] == "-"

    budget = MonthlyBudget(
        year_month=year_month,
        category_id=category.id,
        amount_budgeted=Decimal("300.00"),
    )
    db.add(budget)
    await db.commit()

    assert budget.year_month == year_month


async def test_budget_remaining(db: AsyncSession) -> None:
    """remaining should be amount_budgeted minus amount_spent."""
    category = await _make_category(db, name="Transport")
    budget = MonthlyBudget(
        year_month="2026-04",
        category_id=category.id,
        amount_budgeted=Decimal("200.00"),
        amount_spent=Decimal("75.50"),
    )
    db.add(budget)
    await db.commit()

    assert budget.remaining == Decimal("124.50")


async def test_budget_percent_used(db: AsyncSession) -> None:
    """percent_used should be correct ratio as float."""
    category = await _make_category(db, name="Entertainment")
    budget = MonthlyBudget(
        year_month="2026-04",
        category_id=category.id,
        amount_budgeted=Decimal("100.00"),
        amount_spent=Decimal("45.00"),
    )
    db.add(budget)
    await db.commit()

    assert abs(budget.percent_used - 45.0) < 0.01


async def test_budget_over_budget_flag(db: AsyncSession) -> None:
    """is_over_budget should be True when amount_spent exceeds amount_budgeted."""
    category = await _make_category(db, name="Coffee")
    budget = MonthlyBudget(
        year_month="2026-04",
        category_id=category.id,
        amount_budgeted=Decimal("50.00"),
        amount_spent=Decimal("67.30"),
    )
    db.add(budget)
    await db.commit()

    assert budget.is_over_budget is True
    assert budget.remaining == Decimal("-17.30")


async def test_budget_unique_constraint(db: AsyncSession) -> None:
    """Cannot create two budgets for the same month and category."""
    from sqlalchemy.exc import IntegrityError

    category = await _make_category(db, name="Rent")
    budget1 = MonthlyBudget(
        year_month="2026-04",
        category_id=category.id,
        amount_budgeted=Decimal("2500.00"),
    )
    db.add(budget1)
    await db.commit()

    budget2 = MonthlyBudget(
        year_month="2026-04",
        category_id=category.id,
        amount_budgeted=Decimal("2600.00"),
    )
    db.add(budget2)
    with pytest.raises(IntegrityError):
        await db.commit()
