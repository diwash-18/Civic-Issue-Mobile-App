# Build Plan

## Must-have MVP first

- [x] Confirm scope and retain all four roles: Citizen, Officer, Department Staff and Admin.
- [x] Select Chandragiri Municipality, Kathmandu, Nepal; clearly label any sample data.
- [ ] Confirm ward names/numbers and status transitions before implementation.
- [ ] Create the approved use-case, class, ER, DFD and sequence diagrams.
- [ ] Set up Expo React Native, FastAPI, MySQL, Alembic and seed data.
- [ ] Configure `.env`, CORS, API base URL and server LAN access.
- [ ] Implement authentication: registration, login, refresh, logout and profile.
- [ ] Implement server role and ownership checks for every protected API.
- [ ] Implement ward, category and department master-data models.
- [ ] Implement citizen report creation with title, description, category, ward and GPS/map pin.
- [ ] Add optional report photos, validation, 5 MB/three-photo limit and retry behavior.
- [ ] Generate unique report reference codes such as `CIV-2026-000123`.
- [ ] Implement report detail, citizen "My Reports" list and status timeline.
- [ ] Enforce allowed status transitions, reasons and status-history records on the server.
- [ ] Implement officer queue with ward/category/status/priority filters.
- [ ] Implement officer verify/reject/merge and department assignment workflows.
- [ ] After the Officer flow, implement Department Staff assigned-task, progress and proof-photo workflows.
- [ ] Implement admin management for users, wards, departments and categories.
- [ ] Implement duplicate suggestions using TF-IDF/cosine similarity and 200 m/30-day candidates.
- [ ] Implement rule-based LOW/MEDIUM/HIGH priority suggestions.
- [ ] Add basic dashboard counts, resolution time, status distribution and monthly trends.
- [ ] Add in-app notification storage and notification list.
- [ ] Add loading, empty, error and retry states to mobile lists and forms.
- [ ] Test the complete flow: submit -> review -> assign -> in progress -> resolved -> closed.
- [ ] Run unit, API, real-phone and 5-10 person usability tests; record failures.
- [ ] Prepare README, migration/seed files, Swagger, test report, diagrams, slides and demo accounts.

## Should-have after the Must flow is stable

- [ ] Add DBSCAN hotspot map.
- [ ] Add password change, search and citizen rating after resolution.
- [ ] Add before/after photos and "me too" support.
- [ ] Allow reopening within 7 days of resolution.

## Could-have only if the MVP and tests are complete

- [ ] Add Nepali language, offline drafts, remote push, monthly forecast and SLA alerts.
- [ ] Add dark mode and CSV/PDF export.

## Not to build in this project

- [ ] Payments, public social comments, live staff tracking or chat.
- [ ] Automatic rejection/merge, emergency dispatch or deep-learning image classification.
