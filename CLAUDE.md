# Finance Automation — AI Context

This is a personal finance automation system for a two-person household. It replaces a
manual weekly budgeting workflow with automatic transaction ingestion, categorization,
budget tracking, and a Google Sheets dashboard.

---

## Architecture Decisions (Do Not Change Without Discussion)

| Decision | Choice | Reason |
|---|---|---|
| Data scoping | Household-only | No per-person tracking; all budgets are shared |
| Plaid integration | Fixtures first | Build and test without live credentials |
| Job scheduling | APScheduler in-process | Zero-ops, embedded in FastAPI lifespan |
| DB driver | asyncpg | Async-native PostgreSQL driver |
| ORM style | SQLAlchemy 2.0 `Mapped`/`mapped_column` | Never use old `Column()` style |
| Money type | `decimal.Decimal` | Never use `float` for monetary values |
| Sync strategy | `sync_state` → `PlaidItem.sync_cursor` | Cursor stored on plaid_items table |
| Deletes | Soft-delete only on transactions | `deleted_at` column, never hard-delete |
| Affordability | Stateless (no persistence in M1-M5) | Add `affordability_checks` table in M6 |

---

## Core Architectural Rules

1. **PostgreSQL is the source of truth.** Google Sheets is a view layer only.
2. **Deterministic rule engine first.** OpenAI is fallback, never primary.
3. **All sync jobs must be idempotent.** Cursor-based, upsert-safe.
4. **AI must never invent amounts or balances.** Always compute numerically first, explain second.
5. **Raw Plaid payload always stored** alongside normalized transaction record.
6. **Manual overrides persist** and are logged (`override_category_id`, `override_note`, `override_at` on transactions).

---

## Stack

- Python 3.11
- FastAPI 0.111+
- SQLAlchemy 2.0 (async) + asyncpg
- Alembic (migrations)
- Pydantic v2 + pydantic-settings
- APScheduler[asyncio] for background jobs
- PostgreSQL 14 (local: Homebrew)
- Google Sheets API (added in M5)
- OpenAI API (added in M7)
- Twilio WhatsApp (added in M8)

---

## SQLAlchemy 2.0 Conventions

Always use the new mapped style:

```python
class Transaction(Base, TimestampMixin):
    __tablename__ = "transactions"
    id: Mapped[int] = mapped_column(primary_key=True)
    amount: Mapped[Decimal] = mapped_column(Numeric(12, 2))
    pending: Mapped[bool] = mapped_column(default=False)
    deleted_at: Mapped[datetime | None] = mapped_column(nullable=True)
```

Never use:
```python
id = Column(Integer, primary_key=True)  # OLD STYLE - forbidden
```

For relationships, always use `selectinload` explicitly. Never rely on lazy loading
(raises `MissingGreenlet` in async context).

---

## Async Session Rules

`expire_on_commit=False` is mandatory:
```python
async_session_factory = async_sessionmaker(engine, expire_on_commit=False)
```
Without it, accessing ORM attributes after `await session.commit()` raises `MissingGreenlet`.

Never call `asyncio.run()` inside a route or service.
Never use `session.query()` (SQLAlchemy 1.x style).

---

## Two DB URLs Required

```python
# app/config.py
DATABASE_URL: str        # postgresql+asyncpg://... (for FastAPI app)
SYNC_DATABASE_URL: str   # postgresql+psycopg2://... (for Alembic only)
```

Alembic runs synchronously and cannot use asyncpg. Always use `SYNC_DATABASE_URL` in
`alembic/env.py`.

---

## Money Rules

- DB column: `Numeric(12, 2)` → Python type: `Decimal`
- Use `app/utils/money.py` helpers: `to_cents()`, `from_cents()`
- Zero floats for any financial value anywhere in this codebase

---

## Alembic Warning

`alembic/env.py` **must** import every model explicitly, or Alembic silently generates
migrations that drop tables it doesn't know about.

```python
# DO NOT REMOVE ANY OF THESE IMPORTS
from app.models import (  # noqa: F401
    base, account, transaction, category, budget, goal, rule, plaid_item
)
target_metadata = Base.metadata
```

---

## Running Locally

Prerequisites: Python 3.11, PostgreSQL 14 via Homebrew

```bash
# One-time setup
bash scripts/local_bootstrap.sh

# Daily dev
brew services start postgresql@14
uvicorn app.main:app --reload --port 8000

# Migrations (after model changes)
alembic revision --autogenerate -m "describe_change"
alembic upgrade head

# Tests
pytest -v
pytest tests/test_routes/       # routes only
pytest -k "test_sync"           # pattern match
```

---

## Environment Variables

Copy `.env.example` to `.env` and fill in values before running.
Never commit `.env`. Never commit real API keys.

---

## Current Milestone: M2 — Transaction sync (Plaid fixtures) + normalization

**M1 complete** ✓ All 14 tests pass. DB has 60 categories, 20 sample budgets.

### M1 lessons learned
- Local PostgreSQL requires `psql -U username -d postgres` to create DBs (not bare `createdb`)
- `conftest.py` test engine must use `poolclass=NullPool` to prevent asyncpg "operation in progress" errors when tests reuse the event loop between fixtures
- `app/utils/logging.py` `get_logger()` wraps the standard logger with sensitive-field redaction

**M2 goals:**
- [ ] Install `plaid-python` SDK
- [ ] Create `tests/fixtures/plaid_transactions.json` with realistic sandbox payloads
- [ ] Implement `PlaidClient` wrapper in `app/clients/plaid_client.py`
- [ ] Implement `sync_service.py` — cursor-based sync, upsert using `ON CONFLICT`
- [ ] Implement `normalization_service.py` — Plaid raw → Transaction domain object
- [ ] Handle added / modified / removed transaction arrays
- [ ] Tests: duplicate prevention, pending→posted transition, removed soft-delete

**Next milestone:** M2 — Transaction sync with Plaid fixtures

---

## Milestone Sequence

1. M1: Scaffold + DB + health endpoints ← **current**
2. M2: Transaction sync (Plaid fixtures) + normalization
3. M3: Categorization rule engine + manual overrides
4. M4: Monthly budget calculations + summary endpoints
5. M5: Google Sheets refresh + dashboard tabs
6. M6: Affordability engine
7. M7: OpenAI explanation layer + category fallback
8. M8: Twilio WhatsApp webhook + finance commands
9. M9: Harden + document + deployment prep
