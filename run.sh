#!/bin/bash
# ══════════════════════════════════════════════════════
#  SAGAR NITESH AUTOMATIONS — One-Click Startup Script
#  Works on: Linux / macOS
# ══════════════════════════════════════════════════════

set -e

echo ""
echo "═══════════════════════════════════════════"
echo "   SAGAR NITESH AUTOMATIONS"
echo "   Society Management System"
echo "═══════════════════════════════════════════"
echo ""

# ── Check Python ──
if ! command -v python3 &> /dev/null; then
  echo "ERROR: python3 not found. Please install Python 3.9+"
  exit 1
fi

PYTHON=python3
echo "[1/5] Python found: $($PYTHON --version)"

# ── Create virtual environment if not exists ──
if [ ! -d "venv" ]; then
  echo "[2/5] Creating virtual environment..."
  $PYTHON -m venv venv
else
  echo "[2/5] Virtual environment exists — skipping."
fi

# ── Activate venv ──
source venv/bin/activate

# ── Install dependencies ──
echo "[3/5] Installing dependencies (Django, Pillow)..."
pip install -r requirements.txt -q

# ── Run migrations ──
echo "[4/5] Setting up database..."
python manage.py makemigrations society_app --no-input
python manage.py migrate --no-input

# ── Seed data (only first time) ──
if [ ! -f ".seeded" ]; then
  echo "[5/5] Loading sample data..."
  python seed_data.py
  touch .seeded
else
  echo "[5/5] Sample data already loaded — skipping."
fi

echo ""
echo "═══════════════════════════════════════════"
echo "   ✅ READY! Server starting..."
echo ""
echo "   URL:  http://127.0.0.1:8000"
echo ""
echo "   LOGINS:"
echo "   admin     / admin123      (Admin)"
echo "   resident1 / resident123   (Resident)"
echo "   guard1    / guard123      (Security)"
echo "═══════════════════════════════════════════"
echo ""

python manage.py runserver 0.0.0.0:8000
