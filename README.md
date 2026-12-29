# Civic Issue Mobile App

Smart Civic Issue Reporting with Predictive Analytics is a proposed civic reporting mobile application for a pilot in Chandragiri Municipality, Kathmandu, Nepal. Any municipality, ward or report records used before real approved data is available must be clearly labelled as sample data.

## Project documents

- [`docs/Civic_Issue_Mobile_SRS.pdf`](docs/Civic_Issue_Mobile_SRS.pdf) — original requirements document.
- [`docs/SRS.md`](docs/SRS.md) — complete Markdown text extracted from the source SRS.
- [`docs/PLAN.md`](docs/PLAN.md) — staged build plan, Must features first.
- [`AGENTS.md`](AGENTS.md) — concise repository guidance.
- [`.github/copilot-instructions.md`](.github/copilot-instructions.md) — stack, structure and engineering rules.

## Planned stack

- Mobile: React Native with Expo and TypeScript.
- Backend: Python with FastAPI.
- Database: MySQL 8; database name: `civic_issue`.
- Analytics: scikit-learn, pandas and NumPy.

## Roles

Citizen, Officer, Department Staff and Admin are separate roles. Department Staff screens follow the Officer workflow.

## Current state

The backend currently contains only its FastAPI health endpoint and MySQL connectivity check. `mobile/` is intentionally empty so Expo can initialize it. No login, database models or other application features have been added.

Backend environment settings are documented in [`backend/.env.example`](backend/.env.example). Set the local MySQL credentials in `backend/.env`; never commit `.env`.

From PowerShell:

```powershell
Set-Location backend
py -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
Copy-Item .env.example .env
# Set DB_PASSWORD in .env if the MySQL account requires one.
uvicorn app.main:app --reload
```

Check `http://127.0.0.1:8000/api/v1/health`. It returns HTTP 503 and `database_connected: false` when the configured MySQL connection fails.

Refer to the SRS for setup and testing details before implementation.
