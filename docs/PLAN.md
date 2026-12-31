# Master Build Plan

The project follows the master prompt phases in order. Stop after each completed phase and wait for `continue`.

## Phase 0: Check the current state

- [x] Inspect the repository and existing scaffold.
- [x] Confirm Node.js: v24.22.3 satisfies the 24.3+ requirement.
- [x] Call `GET /api/v1/health`: MySQL is connected and the endpoint returned HTTP 200.
- [x] Confirm the phone uses Expo Go SDK 58.
- [x] Rewrite this plan to match the master phases.
- [x] Commit and push the Phase 0 documentation updates.

## Phase 1: Database

- [x] Create all SRS tables, including `report_supports`, `refresh_tokens`, `hotspots`, and `report_feedback`.
- [x] Add indexes, foreign keys, Alembic migrations and `database/schema.sql`.
- [x] Add separate JSON mock-data files and fixed-seed generation.
- [x] Add the safe, repeatable seed script and database documentation.
- [x] Verify mock row counts and migration consistency.

## Phase 2: Authentication - backend

- [x] Implement register, login, refresh, logout, profile and change-password endpoints.
- [x] Add Argon2/bcrypt passwords, JWTs and role dependencies.
- [x] Add login rate limiting, CORS and backend tests.

## Phase 3: Mobile foundation and login

- [x] Scaffold Expo in `mobile/` with the blank TypeScript template for the confirmed Expo SDK.
- [x] Add the theme, reusable components, secure token storage and typed API client.
- [x] Add token refresh, mock switch and role-based navigation.
- [x] Build Splash, Login, Register and Profile screens.
- [x] Run the app on a physical phone over LAN against the real backend.

## Phase 4: Citizen reporting

- [x] Build ward/category, report creation, photo, location and sensitive-place endpoints.
- [x] Build Home, My Reports, report detail, timeline and report search/filter screens.
- [x] Add support, information replies, feedback and reopening.
- [x] Add complete loading, empty, error and retry states.

## Phase 5: Officer

- [x] Build queue, detail, verify, information, reject, priority, assignment and close endpoints.
- [x] Add department and department-staff list endpoints.
- [x] Build queue, detail and map screens.

## Phase 6: Staff and notifications

- [x] Build staff task list/detail, progress, on-hold, resolution and proof-photo endpoints.
- [x] Build Staff task screens after the Officer flow.
- [x] Add notifications, unread count and mark-as-read endpoints/screens.

## Phase 7: Admin

- [x] Build list/create/edit/deactivate endpoints for users, departments, wards and categories.
- [x] Build Admin screens and audit-log endpoints.

## Phase 8: Duplicate detection and rule priority

- [x] Implement character n-gram TF-IDF/cosine detection from scratch and compare it in tests.
- [x] Implement candidate filters and the officer duplicate decision workflow.
- [x] Implement rule-based LOW/MEDIUM/HIGH priority.

## Phase 9: Random Forest priority

- [x] Create training, stratified 80/20 evaluation and joblib model saving.
- [x] Report accuracy, precision, recall, F1 and confusion matrix in `docs/EVALUATION.md`.
- [x] State that the evaluation data is synthetic.

## Phase 10: Hotspots and dashboard

- [x] Implement DBSCAN/haversine from scratch and compare it with scikit-learn.
- [x] Build summary, category, ward, status, resolution, overdue, monthly trend and forecast endpoints.
- [x] Build dashboard charts and hotspot map.

## Phase 11: Quality and security

- [x] Review all endpoints for role, ownership, input and file safety.
- [x] Remove photo location metadata and add consent/not-for-emergency notices.
- [x] Test the complete report-to-closed flow for every role.

## Phase 12: Documentation and delivery

- [x] Update setup documentation, API docs and Mermaid diagrams.
- [x] Add `docs/TEST_REPORT.md`, demo script and known limitations.
- [x] Document Android APK/EAS Build and Google Maps API setup.
