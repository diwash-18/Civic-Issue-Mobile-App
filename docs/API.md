# API Reference

Base URL: `/api/v1`

Protected requests use `Authorization: Bearer <access-token>`.

## Authentication

| Method | Path | Role | Purpose |
|---|---|---|---|
| POST | `/auth/register` | Public | Citizen-only registration |
| POST | `/auth/login` | Public | Login and token pair |
| POST | `/auth/refresh` | Public | Rotate refresh and access tokens |
| POST | `/auth/logout` | Public | Revoke refresh token |
| GET | `/auth/me` | Any authenticated role | Current profile |
| PATCH | `/users/me` | Any authenticated role | Update profile |
| POST | `/password/change` | Any authenticated role | Change password |

## Citizens and reports

| Method | Path | Role | Purpose |
|---|---|---|---|
| GET | `/wards` | Authenticated | Pageless ward list |
| GET | `/categories` | Authenticated | Pageless category list |
| POST | `/reports/check-duplicates` | CITIZEN | Check likely duplicates |
| POST | `/reports` | CITIZEN | Create report |
| GET | `/reports` | Role-aware | Paginated, filtered report list |
| GET | `/reports/{id}` | Role/ownership-aware | Detail and timeline |
| POST | `/reports/{id}/attachments` | Owner/STAFF | Upload BEFORE photo |
| POST | `/reports/{id}/support` | CITIZEN | Toggle support |
| POST | `/reports/{id}/reply` | CITIZEN | Reply to information request |
| POST | `/reports/{id}/reopen` | CITIZEN | Reopen within seven days |
| POST | `/reports/{id}/feedback` | CITIZEN | Rating/comment after resolution |

Report list parameters: `status`, `ward`, `category`, `search`, `page`, `page_size`.

## Officers and staff

| Method | Path | Role | Purpose |
|---|---|---|---|
| GET | `/reports/{id}/duplicates` | OFFICER | Compare duplicate candidates |
| PATCH | `/duplicates/{id}` | OFFICER | Confirm or dismiss duplicate |
| PATCH | `/reports/{id}/status` | OFFICER | Status transition |
| PATCH | `/reports/{id}/priority` | OFFICER | Override priority |
| POST | `/reports/{id}/assign` | OFFICER | Assign department/staff |
| GET | `/departments` | OFFICER/ADMIN | Active departments |
| GET | `/departments/{id}/staff` | OFFICER/ADMIN | Department staff |
| GET | `/staff/tasks` | STAFF | Paginated assigned tasks |
| PATCH | `/staff/reports/{id}/status` | STAFF | Update assigned task |
| POST | `/staff/reports/{id}/proof` | STAFF | Upload sanitized AFTER proof |

## Analytics

| Method | Path | Role | Purpose |
|---|---|---|---|
| GET | `/analytics/summary` | OFFICER/ADMIN | Summary, trend, categories, wards and forecast |
| GET | `/analytics/hotspots?page=1&page_size=20` | OFFICER/ADMIN | Paginated DBSCAN hotspots |

## Notifications and administration

| Method | Path | Role | Purpose |
|---|---|---|---|
| GET | `/notifications` | Authenticated | Paginated notifications and unread count |
| PATCH | `/notifications/{id}` | Owner | Mark notification read |
| GET/PATCH/POST | `/admin/users` | ADMIN | List/create/update users |
| GET/PATCH/POST | `/admin/departments` | ADMIN | Manage departments |
| GET/PATCH/POST | `/admin/wards` | ADMIN | Manage wards |
| GET/PATCH/POST | `/admin/categories` | ADMIN | Manage categories |
| GET | `/admin/audit` | ADMIN | Paginated audit log |

## HTTP and error format

Success: normal JSON, `201` for creation and `204` for logout/password/no-response operations.

Errors use:

```json
{
  "error": {
    "code": "REPORT_TRANSITION_CONFLICT",
    "message": "SUBMITTED cannot change to RESOLVED"
  }
}
```

Validation errors use `422` with `code: VALIDATION_ERROR`. File failures use `400`, `413`, `415` or `409` where appropriate. Internal details are not exposed.
