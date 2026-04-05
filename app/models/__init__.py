# Import all models here so Alembic can discover them via Base.metadata.
# DO NOT REMOVE any import — Alembic will silently generate DROP TABLE migrations
# for any table whose model is not imported when autogenerate runs.
from app.models.account import Account  # noqa: F401
from app.models.base import Base  # noqa: F401
from app.models.budget import MonthlyBudget  # noqa: F401
from app.models.category import Category  # noqa: F401
from app.models.goal import Goal  # noqa: F401
from app.models.plaid_item import PlaidItem  # noqa: F401
from app.models.rule import CategoryRule  # noqa: F401
from app.models.transaction import Transaction  # noqa: F401

__all__ = [
    "Base",
    "Account",
    "MonthlyBudget",
    "Category",
    "Goal",
    "PlaidItem",
    "CategoryRule",
    "Transaction",
]
