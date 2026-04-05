"""MonthlyBudget — the planned and actual spending for a category in a given month.

year_month format: "YYYY-MM" (e.g. "2026-04").
amount_spent is recomputed nightly by the recompute_budget_views background job.
Do not manually update amount_spent — let the job handle it.
"""

from decimal import Decimal

from sqlalchemy import ForeignKey, Numeric, String, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import Base, TimestampMixin


class MonthlyBudget(Base, TimestampMixin):
    __tablename__ = "monthly_budgets"
    __table_args__ = (UniqueConstraint("year_month", "category_id", name="uq_budget_month_category"),)

    id: Mapped[int] = mapped_column(primary_key=True)

    # "YYYY-MM" string — simpler than a date column for monthly queries
    year_month: Mapped[str] = mapped_column(String(7), index=True)

    # FK to category
    category_id: Mapped[int] = mapped_column(ForeignKey("categories.id"), index=True)

    # Budget target set by the user
    amount_budgeted: Mapped[Decimal] = mapped_column(Numeric(12, 2))

    # Actual spending — recomputed by background job from posted transactions
    amount_spent: Mapped[Decimal] = mapped_column(Numeric(12, 2), default=Decimal("0.00"))

    # Relationships
    category: Mapped["Category"] = relationship(  # type: ignore[name-defined]  # noqa: F821
        "Category", back_populates="monthly_budgets"
    )

    @property
    def remaining(self) -> Decimal:
        return self.amount_budgeted - self.amount_spent

    @property
    def percent_used(self) -> float:
        if self.amount_budgeted == 0:
            return 0.0
        return float(self.amount_spent / self.amount_budgeted * 100)

    @property
    def is_over_budget(self) -> bool:
        return self.amount_spent > self.amount_budgeted

    def __repr__(self) -> str:
        return (
            f"<MonthlyBudget id={self.id} month={self.year_month} "
            f"category_id={self.category_id} budgeted={self.amount_budgeted}>"
        )
