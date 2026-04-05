"""Category — a transaction category (e.g. Groceries, Dining, Utilities).

Two-level hierarchy: parent categories (Housing, Food) → subcategories (Rent, Groceries).
Seeded by scripts/seed_categories.py. Managed by humans, not auto-generated.
"""

from sqlalchemy import String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import Base, TimestampMixin


class Category(Base, TimestampMixin):
    __tablename__ = "categories"

    id: Mapped[int] = mapped_column(primary_key=True)

    name: Mapped[str] = mapped_column(String(100), unique=True, index=True)
    parent_name: Mapped[str | None] = mapped_column(String(100), nullable=True)

    # Whether this category counts as discretionary spending vs. fixed obligation
    is_discretionary: Mapped[bool] = mapped_column(default=True)

    # Relationships
    transactions: Mapped[list["Transaction"]] = relationship(  # type: ignore[name-defined]  # noqa: F821
        "Transaction",
        foreign_keys="Transaction.category_id",
        back_populates="category",
        lazy="selectin",
    )
    rules: Mapped[list["CategoryRule"]] = relationship(  # type: ignore[name-defined]  # noqa: F821
        "CategoryRule", back_populates="category", lazy="selectin"
    )
    monthly_budgets: Mapped[list["MonthlyBudget"]] = relationship(  # type: ignore[name-defined]  # noqa: F821
        "MonthlyBudget", back_populates="category", lazy="selectin"
    )

    def __repr__(self) -> str:
        return f"<Category id={self.id} name={self.name!r}>"
