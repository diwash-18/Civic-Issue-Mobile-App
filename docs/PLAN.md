# Build Plan

## Phase 0: Check the current state

- [x] Inspect the repository and confirm Node 22.13+ or 24.3+ (Node 24.22.3 confirmed).
- [x] Call `GET /api/v1/health` and confirm MySQL connection behavior (HTTP 200; database connected).
- [x] If database access fails, stop and provide local `.env` instructions without asking for the password in chat (not required).
- [x] Ask for the Expo SDK supported by the user's Expo Go app (Expo Go SDK 58 confirmed).
- [x] Rewrite this plan to match the implementation phases.

## Phase 1: Database

- [x] Create SQLAlchemy models and Alembic migrations for every table in the SRS, including `report_supports`, `refresh_tokens`, `hotspots` and `report_feedback`.
- [x] Add indexes and foreign keys.
- [x] Keep `database/schema.sql` synchronized with migrations.
- [x] Create fixed-seed mock JSON files under `database/mock_data/`.
- [x] Create `database/generate_mock_data.py`, safe `database/seed.py`, and `database/README.md`.
- [x] Seed about 300 realistic fictional Chandragiri reports and verify row counts (300; 15 wards).

## Phase 2: Authentication backend

- [x] Implement citizen registration and login.
- [x] Implement refresh, logout, me, profile update and password change.
- [x] Add Argon2/bcrypt passwords, JWT, role dependencies and login rate limiting.
- [x] Add CORS and backend authentication tests (6 passed).

## Phase 3: Mobile foundation and login

- [x] Create the Expo TypeScript blank app in `mobile/` matching Expo Go SDK 58.
- [x] Add theme, reusable components, secure token storage, typed API client and token refresh.
- [x] Add mock switch, role navigation, Splash, Login, Register and Profile.
- [x] Configure the laptop LAN API URL and verify Expo Metro plus Android bundle startup (phone smoke test pending).

## Phase 4: Citizen reporting

- [x] Build wards/categories and report creation with photos and map location.
- [x] Add sensitive-place flag, Home, My Reports, detail timeline and filters.
- [x] Add support, information replies, feedback and reopen.
- [x] Build backend endpoints and tests together and connect mobile screens (9 backend tests passing).

## Phase 5: Officer

- [x] Build officer queue, detail, verification and information-request flows.
- [x] Add reject reason, priority override, department/staff assignment and close.
- [x] Add department/staff listing endpoints and officer map view (10 backend tests passing).

## Phase 6: Staff and notifications

- [x] Build task list/detail, progress updates and ON_HOLD reason.
- [x] Add resolve proof photos and status history.
- [x] Build in-app notifications, unread count and mark-as-read (11 backend tests passing).

## Phase 7: Admin

- [x] Build user, department, ward and category management.
- [x] Deactivate users and master records rather than hard-delete.
- [x] Build audit log viewing and tests (12 backend tests passing).

## Phase 8: Duplicate detection and rule priority

- [ ] Implement from-scratch character n-gram TF-IDF/cosine duplicate detection.
- [ ] Compare it with scikit-learn in tests.
- [ ] Add duplicate check and officer confirm/dismiss merge workflow.
- [ ] Implement rule priority suggestions.

## Phase 9: Random Forest priority

- [ ] Create training script and stratified 80/20 split.
- [ ] Report accuracy, precision, recall, F1 and confusion matrix.
- [ ] Save the joblib model and keep rule fallback.
- [ ] Write synthetic-data results to `docs/EVALUATION.md`.

## Phase 10: Hotspots and dashboard

- [ ] Implement from-scratch haversine DBSCAN and compare with scikit-learn.
- [ ] Add summary, category, ward, status and resolution analytics.
- [ ] Add overdue reports, monthly trend, 3-month forecast and hotspot map.

## Phase 11: Quality and security

- [ ] Review all protected endpoints for role and ownership.
- [ ] Validate files and inputs and standardize safe JSON errors.
- [ ] Remove photo location metadata and add consent/not-for-emergencies notices.
- [ ] Run end-to-end tests for all roles and fix relevant warnings.

## Phase 12: Documentation and delivery

- [ ] Update README setup instructions and write `docs/API.md`.
- [ ] Add Mermaid use-case, class, ER, DFD, sequence and architecture diagrams.
- [ ] Write `docs/TEST_REPORT.md` and the demo script.
- [ ] Document Android APK/EAS Build steps and Google Maps key setup.
- [ ] Document known limitations.

## Not in scope

- [ ] Payments, chat, public comments or staff live tracking.
- [ ] Automatic rejection/merge or image classification.
- [ ] Remote push notifications in Expo Go.
