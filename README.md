# FrostOps: Food Plant Operations Management

A web app for a fictional Chennai frozen foods company that replaces spreadsheets and phone calls with checked workflows and reports.

![Dashboard](docs/dashboard.png)

## Features
- Login with four roles: Admin, Operator, QC, Supervisor
- Master data: product lines, products, suppliers, machines
- Batch workflow: create, submit, approve or reject, correct and resubmit
- Import of messy historical data with a row-level validation report
- Yield, wastage and rejection reports with CSV and PDF export
- Audit trail of who changed what

## Tech stack
Python, FastAPI, Jinja2, SQLAlchemy, PostgreSQL (Docker), ReportLab, pytest

## Design
Pages call services (business rules), and repositories handle data access.
- **Repository pattern:** `app/repositories`
- **Strategy pattern:** one validation strategy per import file type

## Run it (Windows PowerShell)
1. Clone the repo, then create the environment:

       python -m venv .venv
       .\.venv\Scripts\python -m pip install -r requirements.txt

2. Create a `.env` file with your own values:

       POSTGRES_PASSWORD=choose-a-password
       DATABASE_URL=postgresql+psycopg://foodops:choose-a-password@localhost:5433/foodops
       SECRET_KEY=a-long-random-text

3. Start the database and the app:

       docker compose up -d
       .\.venv\Scripts\python -m app.create_tables
       .\.venv\Scripts\python -m app.create_admin
       .\.venv\Scripts\python -m app.seed_master
       .\.venv\Scripts\python -m uvicorn app.main:app --reload

4. Open http://127.0.0.1:8000

## Tests

    .\.venv\Scripts\python -m pytest --cov=app.services

## Screenshots
![Reports](docs/report.png)
![Import validation](docs/import_report.png)

## Documents
[User manual](docs/user_manual.md) | [Test cases](docs/test_cases.md) | [Scaling plan](docs/scaling.md) | [User stories](docs/user_stories.md)

## Known limitations
- Email/SMS notifications and daily summary (stretch goal) are not built
- Login lockout is held in memory and resets on restart
- No database migrations or list pagination yet
- Local setup only: HTTPS and secure cookies are needed before going online

Built as an internship project with AI assistance.
