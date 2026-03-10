# SAGAR NITESH AUTOMATIONS
## Society Management System

A full-stack Django web application for managing residential societies.

---

## Quick Start (1 command)

**Linux / macOS:**
```bash
chmod +x run.sh && ./run.sh
```

**Windows:**
```
Double-click  run.bat
```

Then open: http://127.0.0.1:8000

---

## Login Credentials

| Role     | Username  | Password    |
|----------|-----------|-------------|
| Admin    | admin     | admin123    |
| Resident | resident1 | resident123 |
| Resident | resident2 | resident123 |
| Security | guard1    | guard123    |

---

## Manual Setup (if scripts fail)

```bash
python3 -m venv venv
source venv/bin/activate          # Linux/Mac
# venv\Scripts\activate           # Windows

pip install -r requirements.txt
python manage.py makemigrations society_app
python manage.py migrate
python seed_data.py
python manage.py runserver
```

## Requirements
- Python 3.9+
- Internet (first run only, to download Django)
