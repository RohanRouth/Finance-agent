"""Transaction — a single financial transaction from a linked account.

Design notes:
- Raw Plaid payload is always stored in raw_payload (jsonb) for auditability.
- Manual category overrides are stored inline (override_category_id, override_note, override_at)
  rather than in a separate table, keeping the audit trail simple.
- Transactions are never hard-deleted. Use deleted_at for soft-delete.
- Amount sign convention: positive = money spent (debit), negative = money received (credit).
  This matches Plaid's convention where purchases are positive amounts.
"""

from datetime import date, datetime
from decimal import Decimal

from sqlalchemy import Date, ForeignKey, Numeric, String, Text
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import Base, TimestampMixin


class Transaction(Base, TimestampMixin):
    __tablename__ = "transactions"

    id: Mapped[int] = mapped_column(primary_key=True)

    # Plaid identifier — unique, used for idempotent upserts
    plaid_transaction_id: Mapped[str] = mapped_column(String(100), unique=True, index=True)

    # FK to account
    account_id: Mapped[int] = mapped_column(ForeignKey("accounts.id"), index=True)

    # Core transaction data
    date: Mapped[date] = mapped_column(Date, index=True)
    authorized_date: Mapped[date | None] = mapped_column(Date, nullable=True)
    merchant_name: Mapped[str | None] = mapped_column(String(200), nullable=True)
    description: Mapped[str] = mapped_column(Text)

    # Amount: positive = purchase/debit, negative = refund/credit (Plaid convention)
    # Use Decimal, never float.
    amount: Mapped[Decimal] = mapped_column(Numeric(12, 2))
    currency_code: Mapped[str] = mapped_column(String(3), default="USD")

    # Status
    pending: Mapped[bool] = mapped_column(default=False)
    # status values: "pending" | "posted" | "removed"
    status: Mapped[str] = mapped_column(String(20), default="posted")

    # Category assigned by rule engine or AI fallback
    category_id: Mapped[int | None] = mapped_column(
        ForeignKey("categories.id"), nullable=True, index=True
    )
    # Source of the category: "rule" | "ai" | "manual" | "uncategorized"
    category_source: Mapped[str | None] = mapped_column(String(20), nullable=True)
    # Confidence 0.0–1.0 (rule = 1.0, AI varies, manual = 1.0)
    category_confidence: Mapped[Decimal | None] = mapped_column(
        Numeric(5, 2), nullable=True
    )

    # Manual override — set when a human corrects the category
    override_category_id: Mapped[int | None] = mapped_column(
        ForeignKey("categories.id"), nullable=True
    )
    override_note: Mapped[str | None] = mapped_column(Text, nullable=True)
    override_at: Mapped[datetime | None] = mapped_column(nullable=True)

    # Budget exclusion (e.g. inter-account transfers, reimbursements)
    ignore_from_budget: Mapped[bool] = mapped_column(default=False)

    # Raw provider payload — always stored for auditability
    raw_payload: Mapped[dict] = mapped_column(JSONB, default=dict)

    # Relationships
    account: Mapped["Account"] = relationship(  # type: ignore[name-defined]  # noqa: F821
        "Account", back_populates="transactions"
    )
    category: Mapped["Category | None"] = relationship(  # type: ignore[name-defined]  # noqa: F821
        "Category",
        foreign_keys=[category_id],
        back_populates="transactions",
    )
    override_category: Mapped["Category | None"] = relationship(  # type: ignore[name-defined]  # noqa: F821
        "Category",
        foreign_keys=[override_category_id],
    )

    @property
    def effective_category_id(self) -> int | None:
        """Returns the override category if set, otherwise the assigned category."""
        return self.override_category_id if self.override_category_id else self.category_id

    def apply_override(self, new_category_id: int, note: str | None = None) -> None:
        """Apply a manual category override and record the timestamp."""
        self.override_category_id = new_category_id
        self.override_note = note
        self.override_at = datetime.utcnow()
        self.category_source = "manual"
        self.category_confidence = Decimal("1.0")

    def __repr__(self) -> str:
        return (
            f"<Transaction id={self.id} date={self.date} "
            f"merchant={self.merchant_name!r} amount={self.amount}>"
        )
