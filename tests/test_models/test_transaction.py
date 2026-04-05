"""Tests for the Transaction model."""

from datetime import date
from decimal import Decimal

import pytest
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.account import Account
from app.models.category import Category
from app.models.plaid_item import PlaidItem
from app.models.transaction import Transaction


async def _make_plaid_item(db: AsyncSession) -> PlaidItem:
    item = PlaidItem(
        plaid_item_id="test-item-001",
        institution_name="Test Bank",
        access_token="access-sandbox-test",
    )
    db.add(item)
    await db.flush()
    return item


async def _make_account(db: AsyncSession, item: PlaidItem) -> Account:
    account = Account(
        plaid_item_id=item.id,
        plaid_account_id="account-001",
        name="Checking",
        account_type="depository",
        account_subtype="checking",
        mask="1234",
    )
    db.add(account)
    await db.flush()
    return account


async def test_transaction_creation(db: AsyncSession) -> None:
    """Transactions should be created with correct defaults."""
    item = await _make_plaid_item(db)
    account = await _make_account(db, item)

    txn = Transaction(
        plaid_transaction_id="txn-001",
        account_id=account.id,
        date=date(2026, 4, 1),
        merchant_name="Whole Foods",
        description="Whole Foods Market",
        amount=Decimal("87.43"),
    )
    db.add(txn)
    await db.commit()

    assert txn.id is not None
    assert txn.pending is False
    assert txn.status == "posted"
    assert txn.ignore_from_budget is False
    assert txn.category_id is None
    assert txn.override_category_id is None
    assert txn.deleted_at is None


async def test_transaction_amount_is_decimal(db: AsyncSession) -> None:
    """Amount must be stored and returned as Decimal, never float."""
    item = await _make_plaid_item(db)
    account = await _make_account(db, item)

    txn = Transaction(
        plaid_transaction_id="txn-002",
        account_id=account.id,
        date=date(2026, 4, 2),
        description="Coffee shop",
        amount=Decimal("4.75"),
    )
    db.add(txn)
    await db.commit()

    assert isinstance(txn.amount, Decimal)
    assert txn.amount == Decimal("4.75")


async def test_transaction_soft_delete(db: AsyncSession) -> None:
    """Soft-deleting a transaction sets deleted_at without removing the row."""
    item = await _make_plaid_item(db)
    account = await _make_account(db, item)

    txn = Transaction(
        plaid_transaction_id="txn-003",
        account_id=account.id,
        date=date(2026, 4, 3),
        description="Gas station",
        amount=Decimal("55.00"),
    )
    db.add(txn)
    await db.commit()

    assert txn.is_deleted is False

    from app.utils.dates import utcnow
    txn.deleted_at = utcnow()
    await db.commit()

    assert txn.is_deleted is True
    assert txn.id is not None  # row still exists


async def test_transaction_manual_override(db: AsyncSession) -> None:
    """apply_override should set override fields and update category_source."""
    item = await _make_plaid_item(db)
    account = await _make_account(db, item)
    category = Category(name="Groceries", is_discretionary=True)
    db.add(category)
    await db.flush()

    txn = Transaction(
        plaid_transaction_id="txn-004",
        account_id=account.id,
        date=date(2026, 4, 4),
        description="Amazon Fresh",
        amount=Decimal("34.21"),
    )
    db.add(txn)
    await db.flush()

    txn.apply_override(new_category_id=category.id, note="This is grocery delivery")
    await db.commit()

    assert txn.override_category_id == category.id
    assert txn.override_note == "This is grocery delivery"
    assert txn.override_at is not None
    assert txn.category_source == "manual"
    assert txn.effective_category_id == category.id


async def test_transaction_effective_category_fallback(db: AsyncSession) -> None:
    """effective_category_id should fall back to category_id if no override."""
    item = await _make_plaid_item(db)
    account = await _make_account(db, item)
    category = Category(name="Dining", is_discretionary=True)
    db.add(category)
    await db.flush()

    txn = Transaction(
        plaid_transaction_id="txn-005",
        account_id=account.id,
        date=date(2026, 4, 5),
        description="Chipotle",
        amount=Decimal("14.50"),
        category_id=category.id,
        category_source="rule",
    )
    db.add(txn)
    await db.commit()

    assert txn.effective_category_id == category.id
