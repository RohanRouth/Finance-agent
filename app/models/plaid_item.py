"""PlaidItem — represents a linked bank/credit card connection via Plaid.

Each item corresponds to one institution login (e.g. Chase, Amex).
One item can have multiple accounts (checking + savings).
The sync_cursor tracks Plaid's /transactions/sync position so syncs are idempotent.
"""

from datetime import datetime

from sqlalchemy import String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import Base, TimestampMixin


class PlaidItem(Base, TimestampMixin):
    __tablename__ = "plaid_items"

    id: Mapped[int] = mapped_column(primary_key=True)

    # Plaid identifiers
    plaid_item_id: Mapped[str] = mapped_column(String(100), unique=True, index=True)
    institution_id: Mapped[str | None] = mapped_column(String(50), nullable=True)
    institution_name: Mapped[str | None] = mapped_column(String(200), nullable=True)

    # Access token — sensitive, never log this value
    access_token: Mapped[str] = mapped_column(Text)

    # Sync cursor for Plaid /transactions/sync — updated after each successful sync
    sync_cursor: Mapped[str | None] = mapped_column(Text, nullable=True, default=None)
    last_synced_at: Mapped[datetime | None] = mapped_column(nullable=True, default=None)
    last_success_at: Mapped[datetime | None] = mapped_column(nullable=True, default=None)

    is_active: Mapped[bool] = mapped_column(default=True)

    # Relationships
    accounts: Mapped[list["Account"]] = relationship(  # type: ignore[name-defined]  # noqa: F821
        "Account", back_populates="plaid_item", lazy="selectin"
    )

    def __repr__(self) -> str:
        return f"<PlaidItem id={self.id} institution={self.institution_name}>"
