"""Goal — a household savings target (e.g. Emergency Fund, Vacation).

Kept simple in M1. No automated contribution tracking yet.
Progress is computed manually or from account balances.
"""

from datetime import date
from decimal import Decimal

from sqlalchemy import Date, Numeric, String
from sqlalchemy.orm import Mapped, mapped_column

from app.models.base import Base, TimestampMixin


class Goal(Base, TimestampMixin):
    __tablename__ = "goals"

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(200))

    target_amount: Mapped[Decimal] = mapped_column(Numeric(12, 2))
    target_date: Mapped[date | None] = mapped_column(Date, nullable=True)

    # How much to save per month toward this goal
    monthly_contribution_target: Mapped[Decimal | None] = mapped_column(
        Numeric(12, 2), nullable=True
    )

    # Manually updated field — set by user or via future contribution tracking
    amount_saved: Mapped[Decimal] = mapped_column(Numeric(12, 2), default=Decimal("0.00"))

    is_active: Mapped[bool] = mapped_column(default=True)

    @property
    def remaining(self) -> Decimal:
        return self.target_amount - self.amount_saved

    @property
    def percent_complete(self) -> float:
        if self.target_amount == 0:
            return 0.0
        return float(self.amount_saved / self.target_amount * 100)

    def __repr__(self) -> str:
        return f"<Goal id={self.id} name={self.name!r} target={self.target_amount}>"
