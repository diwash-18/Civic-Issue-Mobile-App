# Civic Issue Mobile App

Smart Civic Issue Reporting with Predictive Analytics is a proposed civic reporting mobile application for a pilot in Chandragiri Municipality, Kathmandu, Nepal. Any municipality, ward or report records used before real approved data is available must be clearly labelled as sample data.

## Project documents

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

This repository contains planning documents and an empty backend scaffold only. `mobile/` is intentionally empty so Expo can initialize it. No application code has been added.

Backend environment settings are documented in [`backend/.env.example`](backend/.env.example). Copy it to `backend/.env` for local configuration and set credentials locally; never commit `.env`.

Refer to the SRS for setup and testing details before implementation.
