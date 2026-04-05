"""CategoryRule — a merchant-matching rule for automatic transaction categorization.

Rules are applied in priority order (lower number = higher priority).
match_type determines how match_value is compared to the transaction's merchant_name or description.

match_type values:
  "exact"      — case-insensitive exact match on merchant_name
  "contains"   — case-insensitive substring match on merchant_name or description
  "starts_with"— merchant_name starts with match_value (case-insensitive)
  "regex"      — regex match on merchant_name or description

Examples:
  match_type="exact",       match_value="Trader Joe's"    → Groceries
  match_type="contains",    match_value="Whole Foods"     → Groceries
  match_type="starts_with", match_value="AMZN"            → Shopping
  match_type="contains",    match_value="NETFLIX"         → Subscriptions
"""

from sqlalchemy import ForeignKey, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import Base, TimestampMixin

VALID_MATCH_TYPES = {"exact", "contains", "starts_with", "regex"}


class CategoryRule(Base, TimestampMixin):
    __tablename__ = "category_rules"

    id: Mapped[int] = mapped_column(primary_key=True)

    match_type: Mapped[str] = mapped_column(String(20))
    match_value: Mapped[str] = mapped_column(String(500))

    category_id: Mapped[int] = mapped_column(ForeignKey("categories.id"), index=True)

    # Lower priority number = evaluated first
    priority: Mapped[int] = mapped_column(default=100)

    is_active: Mapped[bool] = mapped_column(default=True)

    # Relationships
    category: Mapped["Category"] = relationship(  # type: ignore[name-defined]  # noqa: F821
        "Category", back_populates="rules"
    )

    def __repr__(self) -> str:
        return (
            f"<CategoryRule id={self.id} type={self.match_type!r} "
            f"value={self.match_value!r} category_id={self.category_id}>"
        )
