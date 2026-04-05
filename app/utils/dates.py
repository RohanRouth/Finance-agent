"""Date and time utilities."""

from datetime import date, datetime


def current_year_month() -> str:
    """Return the current month in YYYY-MM format (used as MonthlyBudget.year_month)."""
    today = date.today()
    return f"{today.year:04d}-{today.month:02d}"


def year_month_from_date(d: date) -> str:
    """Convert a date to YYYY-MM format."""
    return f"{d.year:04d}-{d.month:02d}"


def month_start(year_month: str) -> date:
    """Return the first day of a YYYY-MM month string."""
    year, month = year_month.split("-")
    return date(int(year), int(month), 1)


def month_end(year_month: str) -> date:
    """Return the last day of a YYYY-MM month string."""
    import calendar

    year, month = year_month.split("-")
    y, m = int(year), int(month)
    last_day = calendar.monthrange(y, m)[1]
    return date(y, m, last_day)


def utcnow() -> datetime:
    """Return current UTC datetime (use instead of datetime.utcnow() which is deprecated)."""
    from datetime import timezone

    return datetime.now(timezone.utc)
