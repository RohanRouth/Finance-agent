"""Monetary arithmetic helpers.

All financial values in this codebase use decimal.Decimal, never float.
These helpers provide safe conversions and rounding utilities.
"""

from decimal import ROUND_HALF_UP, Decimal


def to_cents(amount: Decimal) -> int:
    """Convert a Decimal dollar amount to integer cents.

    Example: Decimal("12.50") → 1250
    """
    return int(amount.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP) * 100)


def from_cents(cents: int) -> Decimal:
    """Convert integer cents to a Decimal dollar amount.

    Example: 1250 → Decimal("12.50")
    """
    return Decimal(cents) / Decimal("100")


def round_money(amount: Decimal) -> Decimal:
    """Round a Decimal to 2 decimal places using banker-safe ROUND_HALF_UP."""
    return amount.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
