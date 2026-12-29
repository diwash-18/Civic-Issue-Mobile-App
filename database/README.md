# Database setup

The database name is `civic_issue`. SQLAlchemy models and Alembic migrations are the source of truth; `schema.sql` is a matching MySQL reference export.

## Create and migrate

```powershell
Set-Location backend
Copy-Item .env.example .env
# Set DB_PASSWORD and DEMO_PASSWORD in .env.
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m alembic upgrade head
Set-Location ..
.\backend\.venv\Scripts\python.exe database\generate_mock_data.py
.\backend\.venv\Scripts\python.exe database\seed.py
```

The seed script is safe to run twice and refuses `APP_ENV=production`.

## Back up

```powershell
mysqldump -u root -p civic_issue > civic_issue_backup.sql
```

The mock data is fictional academic sample data for Chandragiri Municipality, Kathmandu, Nepal. Ward/area mappings and coordinates are deliberately synthetic.
