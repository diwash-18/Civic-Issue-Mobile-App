# Copilot Project Instructions

## Stack
- Mobile: React Native with Expo and TypeScript (or JavaScript), React Navigation, Axios, TanStack Query, React Hook Form, Expo Location/Image Picker/Secure Store, React Native Maps.
- Backend: Python, FastAPI, Uvicorn, Pydantic, SQLAlchemy 2, Alembic, PyMySQL, PyJWT, Argon2/bcrypt.
- Analytics: pandas, NumPy, scikit-learn, joblib.
- Database: MySQL 8.
- Testing: pytest, Postman, Expo Go on real Android devices.

## Roles
- CITIZEN: register, submit and track own reports, support reports, reopen resolved reports.
- OFFICER: review and reject/merge reports, set priority, assign departments and update status in the own ward.
- DEPARTMENT STAFF: work assigned reports and upload progress/proof. Keep this as a distinct role.
- ADMIN: manage users, wards, departments and categories; deactivate instead of delete.
- Implement all four roles. Build Department Staff screens after the Officer flow.
- Use clearly labelled sample Nepali municipality/ward data for Chandragiri Municipality, Kathmandu, Nepal; never present sample data as real civic reports.

## Folder Structure
- `mobile/src/api/`: Axios client and API services.
- `mobile/src/auth/`: authentication context and secure token storage.
- `mobile/src/navigation/`: role-based navigators.
- `mobile/src/screens/{citizen,officer,staff,admin}/`: role screens.
- `mobile/src/components/`, `hooks/`, `theme/`, `utils/`: shared mobile code.
- `backend/app/core/`: configuration and security.
- `backend/app/models/`, `schemas/`, `repositories/`, `services/`, `routers/`, `analytics/`: layered backend code.
- `backend/alembic/`, `backend/tests/`, `backend/uploads/`.
- `docs/`: SRS, plans, diagrams and test reports.

Keep `mobile/` empty until Expo scaffolds the app. In the backend scaffold, use `.gitkeep` only for empty directories.

## OOP and Architecture Rules
- The mobile app never connects directly to MySQL.
- API routers only handle transport, authentication and validation; put business rules in service classes.
- Use repositories for database queries and SQLAlchemy models for persistence.
- Preserve encapsulation: status transitions belong in `ReportService` and `CivicReport.can_move_to`.
- Keep abstract/reusable bases and strategy implementations for analytics: `Analyzer`, `BaseRepository`, `PriorityStrategy`, `RulePriority`, `ForestPriority`.
- Use composition in `ReportService` for repository, duplicate detector, priority strategy and notifier.
- All status changes must be transactionally paired with status history and notification data.

## Statuses
Normal flow: `SUBMITTED -> UNDER_REVIEW -> ASSIGNED -> IN_PROGRESS -> RESOLVED -> CLOSED`.
Other allowed states: `NEEDS_INFORMATION`, `ON_HOLD`, `REJECTED`, `REOPENED`.
Reject and ON_HOLD require a reason. Resolution requires a remark and should include proof. Any server-disallowed transition must return 409.

## Do Not
- Do not add application code in planning-only changes.
- Do not expose MySQL credentials, JWT secrets or API keys in source.
- Do not read or write SQL directly in routers or mobile screens.
- Do not auto-reject or auto-merge reports; algorithms advise and an officer decides.
- Do not hard-delete reports or users; deactivate users and link duplicates.
- Do not call `localhost` from a physical phone; use the laptop LAN IP.
- Do not present synthetic data or invented accuracy as real evidence.
- Do not bypass role/ownership checks or validate only in the UI.
- Do not add out-of-scope chat, payments, emergency dispatch, deep-learning classification or live tracking to the MVP.
