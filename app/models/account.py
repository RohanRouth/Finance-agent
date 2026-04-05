"""Account — a bank account or credit card linked via a PlaidItem."""

from sqlalchemy import ForeignKey, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import Base, TimestampMixin


class Account(Base, TimestampMixin):
    __tablename__ = "accounts"

    id: Mapped[int] = mapped_column(primary_key=True)

    # FK to PlaidItem
    plaid_item_id: Mapped[int] = mapped_column(ForeignKey("plaid_items.id"), index=True)

    # Plaid identifiers
    plaid_account_id: Mapped[str] = mapped_column(String(100), unique=True, index=True)

    # Display info
    name: Mapped[str] = mapped_column(String(200))
    official_name: Mapped[str | None] = mapped_column(String(200), nullable=True)
    mask: Mapped[str | None] = mapped_column(String(10), nullable=True)  # last 4 digits

    # Account type (depository, credit, investment, loan, etc.)
    account_type: Mapped[str] = mapped_column(String(50))
    account_subtype: Mapped[str | None] = mapped_column(String(50), nullable=True)

    is_active: Mapped[bool] = mapped_column(default=True)

    # Relationships
    plaid_item: Mapped["PlaidItem"] = relationship(  # type: ignore[name-defined]  # noqa: F821
        "PlaidItem", back_populates="accounts"
    )
    transactions: Mapped[list["Transaction"]] = relationship(  # type: ignore[name-defined]  # noqa: F821
        "Transaction", back_populates="account", lazy="selectin"
    )

    @property
    def display_name(self) -> str:
        suffix = f" ···{self.mask}" if self.mask else ""
        return f"{self.name}{suffix}"

    def __repr__(self) -> str:
        return f"<Account id={self.id} name={self.name!r} type={self.account_type}>"
