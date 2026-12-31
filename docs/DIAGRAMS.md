# System Diagrams

All data and locations in these diagrams refer to a fictional academic prototype.

## Architecture

```mermaid
flowchart LR
    M[React Native Expo app]
    R[FastAPI routers]
    S[Service classes]
    P[Repositories]
    DB[(MySQL civic_issue)]
    A[Analytics]
    U[Sanitized photo uploads]
    M -->|JWT JSON| R
    R --> S
    S --> P
    P --> DB
    S --> A
    S --> U
```

## Use case

```mermaid
flowchart TB
    Citizen((Citizen))
    Officer((Officer))
    Staff((Department Staff))
    Admin((Admin))
    Citizen --> Register[Register/Login]
    Citizen --> Report[Create and track report]
    Citizen --> Feedback[Support/reply/reopen/feedback]
    Officer --> Review[Verify/reject/assign/close]
    Officer --> Duplicate[Review duplicate suggestions]
    Officer --> Priority[Override priority]
    Staff --> Tasks[Update assigned work]
    Staff --> Proof[Upload proof photo]
    Admin --> Master[Users/wards/departments/categories]
    Admin --> Audit[Audit logs]
```

## Entity relationship

```mermaid
erDiagram
    WARD ||--o{ USER : contains
    WARD ||--o{ CIVIC_REPORT : location
    DEPARTMENT ||--o{ ISSUE_CATEGORY : owns
    DEPARTMENT ||--o{ USER : employs
    USER ||--o{ CIVIC_REPORT : submits
    ISSUE_CATEGORY ||--o{ CIVIC_REPORT : classifies
    CIVIC_REPORT ||--o{ REPORT_ATTACHMENT : has
    CIVIC_REPORT ||--o{ REPORT_STATUS_HISTORY : tracks
    CIVIC_REPORT ||--o{ REPORT_ASSIGNMENT : assigned
    CIVIC_REPORT ||--o{ REPORT_SUPPORT : supported
    CIVIC_REPORT ||--o{ REPORT_DUPLICATE : compared
    USER ||--o{ NOTIFICATION : receives
    USER ||--o{ AUDIT_LOG : actions
```

## Request flow

```mermaid
sequenceDiagram
    participant M as Mobile screen
    participant API as API service
    participant R as FastAPI router
    participant D as Role dependency
    participant S as Service
    participant Repo as Repository
    participant DB as MySQL
    M->>API: Typed request
    API->>R: HTTP/JSON
    R->>D: Validate JWT and role
    D-->>R: Authenticated user
    R->>S: Validated payload
    S->>Repo: Business operation
    Repo->>DB: Parameterized SQL
    DB-->>Repo: Rows
    Repo-->>S: Entities
    S-->>R: Result or ReportError
    R-->>API: JSON response/error
    API-->>M: Loading/error/retry update
```

## Report workflow

```mermaid
stateDiagram-v2
    [*] --> SUBMITTED
    SUBMITTED --> UNDER_REVIEW
    UNDER_REVIEW --> NEEDS_INFORMATION
    UNDER_REVIEW --> ASSIGNED
    UNDER_REVIEW --> REJECTED
    NEEDS_INFORMATION --> UNDER_REVIEW
    NEEDS_INFORMATION --> REJECTED
    ASSIGNED --> IN_PROGRESS
    ASSIGNED --> ON_HOLD
    IN_PROGRESS --> ON_HOLD
    IN_PROGRESS --> RESOLVED
    ON_HOLD --> IN_PROGRESS
    RESOLVED --> CLOSED
    RESOLVED --> REOPENED
    REOPENED --> UNDER_REVIEW
    REJECTED --> [*]
    CLOSED --> [*]
```
