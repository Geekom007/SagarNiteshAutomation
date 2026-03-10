@echo off
REM ══════════════════════════════════════════════════════
REM  SAGAR NITESH AUTOMATIONS — One-Click Startup Script
REM  Works on: Windows
REM ══════════════════════════════════════════════════════

echo.
echo ═══════════════════════════════════════════
echo    SAGAR NITESH AUTOMATIONS
echo    Society Management System
echo ═══════════════════════════════════════════
echo.

REM ── Check Python ──
python --version >nul 2>&1
IF ERRORLEVEL 1 (
    echo ERROR: Python not found. Install Python 3.9+ from https://python.org
    pause
    exit /b 1
)

echo [1/5] Python found.

REM ── Create virtual environment ──
IF NOT EXIST "venv" (
    echo [2/5] Creating virtual environment...
    python -m venv venv
) ELSE (
    echo [2/5] Virtual environment exists — skipping.
)

REM ── Activate venv ──
call venv\Scripts\activate.bat

REM ── Install dependencies ──
echo [3/5] Installing dependencies...
pip install -r requirements.txt -q

REM ── Migrations ──
echo [4/5] Setting up database...
python manage.py makemigrations society_app --no-input 2>nul
python manage.py migrate --no-input

REM ── Seed data (only first time) ──
IF NOT EXIST ".seeded" (
    echo [5/5] Loading sample data...
    python seed_data.py
    echo. > .seeded
) ELSE (
    echo [5/5] Sample data already loaded — skipping.
)

echo.
echo ═══════════════════════════════════════════
echo    Ready! Opening browser...
echo.
echo    URL:  http://127.0.0.1:8000
echo.
echo    LOGINS:
echo    admin     / admin123      (Admin)
echo    resident1 / resident123   (Resident)
echo    guard1    / guard123      (Security)
echo ═══════════════════════════════════════════
echo.

REM ── Open browser automatically ──
start http://127.0.0.1:8000

python manage.py runserver 0.0.0.0:8000
pause
