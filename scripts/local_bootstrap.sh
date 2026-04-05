#!/usr/bin/env bash
# local_bootstrap.sh — idempotent local dev setup for finance-automation
# Run from the project root: bash scripts/local_bootstrap.sh
set -euo pipefail

echo "=== Finance Automation Local Bootstrap ==="

# ── 1. Ensure PostgreSQL 14 is running ──────────────────────────────────────
echo ""
echo "→ Checking PostgreSQL..."
if ! pg_isready -h localhost -p 5432 -q 2>/dev/null; then
    echo "  Starting PostgreSQL 14 via Homebrew..."
    brew services start postgresql@14
    sleep 2
fi
echo "  PostgreSQL is ready."

# ── 2. Create databases (idempotent) ────────────────────────────────────────
echo ""
echo "→ Creating databases..."
psql -U "$(whoami)" -d postgres -tc "SELECT 1 FROM pg_database WHERE datname='finance_dev'" \
    | grep -q 1 || psql -U "$(whoami)" -d postgres -c "CREATE DATABASE finance_dev;"
psql -U "$(whoami)" -d postgres -tc "SELECT 1 FROM pg_database WHERE datname='finance_test'" \
    | grep -q 1 || psql -U "$(whoami)" -d postgres -c "CREATE DATABASE finance_test;"
echo "  Databases ready: finance_dev, finance_test"

# ── 3. Copy .env if missing ─────────────────────────────────────────────────
echo ""
if [ ! -f ".env" ]; then
    echo "→ Creating .env from .env.example..."
    cp .env.example .env
    echo "  .env created — fill in API keys before using live integrations."
else
    echo "→ .env already exists, skipping."
fi

# ── 4. Install Python dependencies ─────────────────────────────────────────
echo ""
echo "→ Installing Python dependencies..."
pip install -e ".[dev]" --quiet

# ── 5. Run Alembic migrations ───────────────────────────────────────────────
echo ""
echo "→ Running database migrations..."
alembic upgrade head

# ── 6. Seed categories ──────────────────────────────────────────────────────
echo ""
echo "→ Seeding categories..."
python scripts/seed_categories.py

# ── 7. Seed sample budgets ──────────────────────────────────────────────────
echo ""
echo "→ Seeding sample budgets..."
python scripts/seed_sample_budgets.py

# ── Done ────────────────────────────────────────────────────────────────────
echo ""
echo "=== Bootstrap complete! ==="
echo ""
echo "Start the app:"
echo "  uvicorn app.main:app --reload --port 8000"
echo ""
echo "API docs:"
echo "  http://localhost:8000/docs"
echo ""
echo "Health check:"
echo "  curl http://localhost:8000/health"
echo ""
echo "Run tests:"
echo "  pytest -v"
