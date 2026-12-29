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

- [ ] Create all SRS tables, including `report_supports`, `refresh_tokens`, `hotspots`, and `report_feedback`.
- [ ] Add indexes, foreign keys, Alembic migrations and `database/schema.sql`.
- [ ] Add separate JSON mock-data files and fixed-seed generation.
- [ ] Add the safe, repeatable seed script and database documentation.
- [ ] Verify mock row counts and migration consistency.

## Phase 2: Authentication - backend

- [ ] Implement register, login, refresh, logout, profile and change-password endpoints.
- [ ] Add Argon2/bcrypt passwords, JWTs and role dependencies.
- [ ] Add login rate limiting, CORS and backend tests.

## Phase 3: Mobile foundation and login

- [ ] Scaffold Expo in `mobile/` with the blank TypeScript template for the confirmed Expo SDK.
- [ ] Add the theme, reusable components, secure token storage and typed API client.
- [ ] Add token refresh, mock switch and role-based navigation.
- [ ] Build Splash, Login, Register and Profile screens.
- [ ] Run the app on a physical phone over LAN against the real backend.

## Phase 4: Citizen reporting

- [ ] Build ward/category, report creation, photo, location and sensitive-place endpoints.
- [ ] Build Home, My Reports, report detail, timeline and report search/filter screens.
- [ ] Add support, information replies, feedback and reopening.
- [ ] Add complete loading, empty, error and retry states.

## Phase 5: Officer

- [ ] Build queue, detail, verify, information, reject, priority, assignment and close endpoints.
- [ ] Add department and department-staff list endpoints.
- [ ] Build queue, detail and map screens.

## Phase 6: Staff and notifications

- [ ] Build staff task list/detail, progress, on-hold, resolution and proof-photo endpoints.
- [ ] Build Staff task screens after the Officer flow.
- [ ] Add notifications, unread count and mark-as-read endpoints/screens.

## Phase 7: Admin

- [ ] Build list/create/edit/deactivate endpoints for users, departments, wards and categories.
- [ ] Build Admin screens and audit-log endpoints.

## Phase 8: Duplicate detection and rule priority

- [ ] Implement character n-gram TF-IDF/cosine detection from scratch and compare it in tests.
- [ ] Implement candidate filters and the officer duplicate decision workflow.
- [ ] Implement rule-based LOW/MEDIUM/HIGH priority.

## Phase 9: Random Forest priority

- [ ] Create training, stratified 80/20 evaluation and joblib model saving.
- [ ] Report accuracy, precision, recall, F1 and confusion matrix in `docs/EVALUATION.md`.
- [ ] State that the evaluation data is synthetic.

## Phase 10: Hotspots and dashboard

- [ ] Implement DBSCAN/haversine from scratch and compare it with scikit-learn.
- [ ] Build summary, category, ward, status, resolution, overdue, monthly trend and forecast endpoints.
- [ ] Build dashboard charts and hotspot map.

## Phase 11: Quality and security

- [ ] Review all endpoints for role, ownership, input and file safety.
- [ ] Remove photo location metadata and add consent/not-for-emergency notices.
- [ ] Test the complete report-to-closed flow for every role.

## Phase 12: Documentation and delivery

- [ ] Update setup documentation, API docs and Mermaid diagrams.
- [ ] Add `docs/TEST_REPORT.md`, demo script and known limitations.
- [ ] Document Android APK/EAS Build and Google Maps API setup.
