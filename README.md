# Civic Issue Mobile App

An academic prototype for reporting civic issues in **Chandragiri Municipality, Kathmandu, Nepal**. The project uses React Native with Expo and a Python FastAPI/MySQL backend. All municipality areas, ward mappings, coordinates, users and reports are fictional sample data unless explicitly replaced with approved real data.

## Project documents

- [Software requirements specification](docs/SRS.md)
- [Original SRS PDF](docs/Civic_Issue_Mobile_SRS.pdf)
- [Build plan](docs/PLAN.md)
- [API reference](docs/API.md)
- [System diagrams](docs/DIAGRAMS.md)
- [Random Forest evaluation](docs/EVALUATION.md)
- [Test report](docs/TEST_REPORT.md)
- [Demo and APK delivery guide](docs/DELIVERY.md)
- [Database setup](database/README.md)
- [Agent guidance](AGENTS.md)
- [Copilot project instructions](.github/copilot-instructions.md)

## Stack

- Mobile: React Native, Expo SDK 58, TypeScript, React Navigation, TanStack Query, Axios, Expo Secure Store, Location and Image Picker.
- Backend: Python 3.14, FastAPI, SQLAlchemy 2, Alembic, PyMySQL, Pydantic, JWT and Argon2.
- Database: MySQL 8.0, database name `civic_issue`.
- Analytics: pandas, NumPy, scikit-learn, joblib.

## Roles

- CITIZEN: register, submit, track, support and reopen own reports.
- OFFICER: review, reject/merge, set priority, assign and close reports.
- STAFF: update assigned tasks and upload progress/proof photos.
- ADMIN: manage users and master data and review audit logs.

## Prerequisites

- Windows with PowerShell
- Node.js 24.3+ and npm
- Expo Go SDK 58 on the test phone
- Python 3.14
- MySQL 8.0
- VS Code

## Backend setup

```powershell
Set-Location "C:\Users\Dell\Desktop\Civic Issue Mobile App\backend"
py -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
Copy-Item .env.example .env
python -m alembic upgrade head
Set-Location ..
.\backend\.venv\Scripts\python.exe database\generate_mock_data.py
.\backend\.venv\Scripts\python.exe database\seed.py
Set-Location backend
python -m uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
```

Set `DB_PASSWORD`, `DEMO_PASSWORD` and `JWT_SECRET` in the ignored `backend/.env`. Never commit `.env`.

Verification URLs:

- Health: `http://localhost:8000/api/v1/health`
- Swagger: `http://localhost:8000/docs`

## Mobile setup

Copy `mobile/.env.example` to `mobile/.env`, replace the example LAN address with `ipconfig` output, and keep `EXPO_PUBLIC_USE_MOCKS=false` for real API testing.

```powershell
Set-Location "C:\Users\Dell\Desktop\Civic Issue Mobile App\mobile"
npm install
npx expo start
npx tsc --noEmit
npx expo-doctor
```

Phone and laptop must be on the same Wi-Fi. Use the laptop LAN IP, not `localhost`, in the phone environment.

For mock preview:

```text
EXPO_PUBLIC_USE_MOCKS=true
```

## Database and mock data

The database name is `civic_issue`. SQLAlchemy/Alembic are the source of truth and `database/schema.sql` is kept as a reference schema.

```powershell
Set-Location "C:\Users\Dell\Desktop\Civic Issue Mobile App"
.\backend\.venv\Scripts\python.exe database\generate_mock_data.py
.\backend\.venv\Scripts\python.exe database\seed.py
```

The seed script refuses to run with `APP_ENV=production` and is safe to run repeatedly.

## Testing

```powershell
Set-Location "C:\Users\Dell\Desktop\Civic Issue Mobile App\backend"
.\.venv\Scripts\python.exe -m pytest -q

Set-Location "..\mobile"
npx tsc --noEmit
npx expo-doctor
```

## Key limitations

- This is an academic prototype, not a production municipal service.
- Mock reports and ward coordinates are fictional.
- Priority and duplicate/cluster outputs are advisory; officers decide.
- Real push notifications are outside the Expo Go MVP.
