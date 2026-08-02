# Authorized Web Security Scanner

## System Architecture

**Document Version:** 0.1  
**Project Status:** Planning  
**Project Owner:** X  
**Repository:** `authorized-web-security-scanner`

**Related Documents:**

- `PROJECT_CHARTER.md`
- `docs/REQUIREMENTS.md`
- `docs/SECURITY_MODEL.md`

---

# 1. Purpose

This document defines the technical architecture of the Authorized Web Security Scanner.

It explains:

- The architectural style.
- System components.
- Component responsibilities.
- Trust boundaries.
- Data flows.
- Frontend structure.
- Backend structure.
- Background processing.
- Scanner execution.
- Database responsibilities.
- Report generation.
- Deployment topology.
- Failure handling.
- Scalability.
- Observability.
- Testing boundaries.
- Major technical decisions.

This document defines architecture only. It does not contain the complete database schema or final API contract.

---

# 2. Architectural Goals

The architecture must support the following goals:

1. Secure target validation.
2. Strict authorization and data isolation.
3. Safe outbound scanner requests.
4. Asynchronous scan execution.
5. Clear separation of responsibilities.
6. Testable business logic.
7. Reliable failure recovery.
8. Controlled resource usage.
9. Maintainable modular code.
10. Provider-independent deployment where practical.
11. Future scaling without premature microservices.
12. Safe report storage and download.
13. Strong observability and auditability.
14. Incremental implementation.
15. Low-cost development and deployment.

---

# 3. Architectural Style

The initial system will use a:

```text
Modular Monolith with Asynchronous Workers
```

The main backend will remain one Django project but will be divided into independent domain modules.

Long-running operations will execute in separate Celery worker processes.

The initial architecture will not use microservices.

---

## 3.1 Why a Modular Monolith

A modular monolith is selected because it provides:

- Simpler local development.
- Easier database transactions.
- Lower deployment complexity.
- Easier debugging.
- Lower infrastructure cost.
- Clear module boundaries.
- A path toward future service extraction.

The application must still avoid placing all logic inside Django views or models.

---

## 3.2 Future Service Extraction

The following components may later become independent services:

- Scanner execution service.
- Report generation service.
- Notification service.
- Audit and analytics service.
- Administrative control service.

Service extraction is not required for the first release.

---

# 4. High-Level Architecture

```mermaid
flowchart LR
    U[User Browser]

    subgraph Frontend
        F[React Web Application]
    end

    subgraph Backend
        API[Django REST API]
        AUTH[Authentication and Authorization]
        TARGETS[Target and Verification Service]
        SCANS[Scan Orchestration Service]
        FINDINGS[Findings Service]
        REPORTS[Report Service]
        AUDIT[Audit Service]
    end

    subgraph Async
        REDIS[(Redis)]
        WORKER[Celery Worker]
        SCHEDULER[Celery Scheduler - Optional]
    end

    subgraph Data
        DB[(PostgreSQL)]
        STORAGE[(Private Report Storage)]
    end

    subgraph External
        TARGET[Authorized Target Website]
        EMAIL[Email Provider - Optional]
        MONITORING[Monitoring Provider - Optional]
    end

    U --> F
    F --> API

    API --> AUTH
    API --> TARGETS
    API --> SCANS
    API --> FINDINGS
    API --> REPORTS
    API --> AUDIT

    AUTH --> DB
    TARGETS --> DB
    SCANS --> DB
    FINDINGS --> DB
    REPORTS --> DB
    AUDIT --> DB

    SCANS --> REDIS
    REDIS --> WORKER
    SCHEDULER --> REDIS

    WORKER --> DB
    WORKER --> TARGET
    WORKER --> STORAGE

    REPORTS --> STORAGE
    AUTH -. optional .-> EMAIL
    API -. telemetry .-> MONITORING
    WORKER -. telemetry .-> MONITORING
```

---

# 5. Main System Components

The system contains the following primary components:

1. React frontend.
2. Django REST API.
3. PostgreSQL database.
4. Redis broker and cache.
5. Celery worker.
6. Scanner engine.
7. Safe outbound request gateway.
8. Report generator.
9. Private report storage.
10. Audit and observability system.
11. Optional external services.

---

# 6. Frontend Architecture

## 6.1 Technology Direction

The proposed frontend stack is:

- React.
- TypeScript.
- Vite.
- Tailwind CSS.
- React Router.
- TanStack Query.
- React Hook Form.
- Zod or an equivalent schema validator.
- Vitest.
- Testing Library.
- Playwright for end-to-end testing.

Final package versions will be selected during repository setup.

---

## 6.2 Frontend Responsibilities

The frontend is responsible for:

- User interface rendering.
- Form input collection.
- Client-side validation for usability.
- Navigation.
- API communication.
- Loading and error states.
- Scan progress display.
- Findings presentation.
- Report actions.
- Accessibility.
- Responsive design.

The frontend is not responsible for enforcing security permissions.

---

## 6.3 Frontend Module Structure

Proposed structure:

```text
frontend/
├── src/
│   ├── app/
│   │   ├── router/
│   │   ├── providers/
│   │   └── configuration/
│   │
│   ├── api/
│   │   ├── client.ts
│   │   ├── errors.ts
│   │   └── generated-or-manual-types/
│   │
│   ├── features/
│   │   ├── authentication/
│   │   ├── dashboard/
│   │   ├── targets/
│   │   ├── verification/
│   │   ├── scans/
│   │   ├── findings/
│   │   ├── reports/
│   │   ├── notifications/
│   │   └── administration/
│   │
│   ├── components/
│   │   ├── ui/
│   │   ├── forms/
│   │   ├── layout/
│   │   └── feedback/
│   │
│   ├── hooks/
│   ├── utilities/
│   ├── styles/
│   ├── test/
│   └── main.tsx
│
├── public/
├── package.json
├── tsconfig.json
├── vite.config.ts
└── .env.example
```

---

## 6.4 Feature-Based Organization

Frontend code will be organized primarily by feature rather than by file type.

Example:

```text
features/targets/
├── api/
├── components/
├── hooks/
├── pages/
├── schemas/
├── types/
└── tests/
```

This structure keeps target-related code together.

---

## 6.5 Frontend State

State will be divided into:

### Server State

Managed by TanStack Query:

- User profile.
- Targets.
- Verification status.
- Scans.
- Findings.
- Reports.
- Dashboard statistics.

### Local UI State

Managed by React state or focused context:

- Dialog visibility.
- Filters.
- Form steps.
- Temporary user selections.
- Navigation state.

A large global state library will not be added unless a clear need appears.

---

## 6.6 Authentication State

Recommended authentication architecture:

- Short-lived access token.
- Access token stored in application memory.
- Rotating refresh token stored in a secure `HttpOnly` cookie.
- Refresh credential never exposed directly to frontend JavaScript.
- Automatic access-token renewal through an approved refresh endpoint.
- Logout revokes the refresh credential.

Production frontend and backend should use the same registrable domain when possible.

Example:

```text
app.example.com
api.example.com
```

This reduces cross-site cookie complexity.

The final implementation must include CSRF protection for cookie-based credential endpoints.

---

## 6.7 API Client

The frontend API client will:

- Use one configured base URL.
- Attach the short-lived access credential.
- Include request identifiers when required.
- Handle token expiration.
- Normalize API errors.
- Avoid infinite refresh loops.
- Support request cancellation.
- Avoid logging sensitive request content.

---

## 6.8 Scan Progress

The first version will use controlled polling.

Example behavior:

```text
GET /api/v1/scans/{scan_id}/
```

Polling interval:

- Approximately every 2 to 5 seconds while active.
- Stop when scan reaches a terminal state.
- Slow down after repeated failures.
- Pause when the page is hidden where appropriate.

WebSocket or Server-Sent Events may be added later.

Polling is selected initially because it is:

- Simpler.
- Easier to deploy.
- Easier to test.
- Less dependent on provider-specific connection limits.

---

# 7. Backend Architecture

## 7.1 Technology Direction

The proposed backend stack is:

- Python.
- Django.
- Django REST Framework.
- PostgreSQL.
- Celery.
- Redis.
- Structured logging.
- OpenAPI schema generation.
- Pytest.
- Ruff.
- Mypy where practical.

Final versions will be selected during implementation setup.

---

## 7.2 Backend Responsibilities

The backend is responsible for:

- Authentication.
- Authorization.
- Resource ownership.
- Input validation.
- Target verification.
- Scan scope management.
- Scan orchestration.
- Background task submission.
- Finding storage.
- Report authorization.
- Audit logging.
- Rate limiting.
- API error formatting.
- Security policy enforcement.

---

## 7.3 Proposed Backend Structure

```text
backend/
├── manage.py
│
├── config/
│   ├── settings/
│   │   ├── base.py
│   │   ├── local.py
│   │   ├── test.py
│   │   └── production.py
│   ├── urls.py
│   ├── asgi.py
│   ├── wsgi.py
│   └── celery.py
│
├── apps/
│   ├── accounts/
│   ├── targets/
│   ├── verifications/
│   ├── scan_profiles/
│   ├── scans/
│   ├── findings/
│   ├── reports/
│   ├── audit/
│   └── health/
│
├── scanner/
│   ├── engine/
│   ├── detectors/
│   ├── transport/
│   ├── policies/
│   ├── redaction/
│   └── exceptions/
│
├── common/
│   ├── api/
│   ├── errors/
│   ├── logging/
│   ├── permissions/
│   ├── pagination/
│   ├── rate_limits/
│   ├── identifiers/
│   └── testing/
│
├── tests/
├── requirements/
└── .env.example
```

---

# 8. Backend Layering

Each backend module should use the following logical layers:

```text
API Layer
↓
Application Service Layer
↓
Domain and Policy Layer
↓
Repository / ORM Layer
↓
Database
```

---

## 8.1 API Layer

The API layer contains:

- DRF views or viewsets.
- Serializers.
- Request parsing.
- Response formatting.
- Permission entry points.
- Pagination.
- HTTP status handling.

The API layer must remain thin.

It must not contain scanner execution logic.

---

## 8.2 Application Service Layer

The service layer coordinates operations such as:

- Creating a target.
- Starting verification.
- Creating a scan.
- Cancelling a scan.
- Finalizing scan results.
- Generating a report.
- Suspending a user.

Services may use database transactions.

---

## 8.3 Domain and Policy Layer

The domain and policy layer contains rules such as:

- Whether a target may be scanned.
- Whether a profile requires verification.
- Whether a scan may be cancelled.
- Whether a report may be regenerated.
- Whether a redirect remains in scope.
- Whether a destination address is safe.

These rules should be testable without HTTP views.

---

## 8.4 ORM and Persistence Layer

Django models will provide persistence.

Complex database operations may use:

- Model managers.
- QuerySets.
- Repository-like helper modules.
- Transaction services.

Business rules must not depend entirely on model `save()` methods or signals.

---

# 9. Backend Domain Modules

## 9.1 Accounts Module

Responsibilities:

- User model.
- Registration.
- Login.
- Logout.
- Credential refresh.
- Password reset.
- Email verification.
- Account status.
- Role management.
- Authentication audit events.

---

## 9.2 Targets Module

Responsibilities:

- Target creation.
- Target normalization.
- Target ownership.
- Target status.
- Scope association.
- Target deletion.
- Blocking and disabling.

---

## 9.3 Verifications Module

Responsibilities:

- Verification-token generation.
- DNS verification.
- File verification.
- Meta-tag verification.
- Verification expiration.
- Attempt limits.
- Verification audit events.

---

## 9.4 Scan Profiles Module

Responsibilities:

- Profile definitions.
- Profile versioning.
- Detector membership.
- Scan limits.
- Verification requirements.
- Profile activation.
- Administrator configuration.

---

## 9.5 Scans Module

Responsibilities:

- Scan creation.
- Status transitions.
- Progress tracking.
- Cancellation.
- Task submission.
- Task locking.
- Scan statistics.
- User scan history.

---

## 9.6 Findings Module

Responsibilities:

- Finding creation.
- Severity values.
- Confidence values.
- Validation status.
- Evidence handling.
- Deduplication.
- User review status.
- Finding statistics.

---

## 9.7 Reports Module

Responsibilities:

- Report requests.
- Report versions.
- PDF generation tasks.
- Private storage references.
- Checksums.
- Download authorization.
- Expiration.

---

## 9.8 Audit Module

Responsibilities:

- Append-only application audit events.
- Actor identification.
- Resource identification.
- Security event categorization.
- Administrator review.
- Safe metadata.
- Retention rules.

---

## 9.9 Health Module

Responsibilities:

- API health.
- Database health.
- Redis health.
- Worker availability.
- Storage availability.
- Deployment readiness.

Public health endpoints must not reveal sensitive infrastructure details.

---

# 10. Scanner Architecture

The scanner will be divided into four main parts:

```text
Scan Orchestrator
Safe Transport Gateway
Detectors
Result Normalizer
```

---

## 10.1 Scan Orchestrator

The orchestrator is responsible for:

- Loading the scan.
- Rechecking eligibility.
- Loading the immutable scope snapshot.
- Selecting detectors.
- Enforcing request budgets.
- Enforcing time budgets.
- Updating progress.
- Checking cancellation.
- Collecting detector results.
- Finalizing the scan.

The orchestrator must not send HTTP requests directly.

---

## 10.2 Safe Transport Gateway

All outbound HTTP requests must pass through one centralized gateway.

No detector may use `requests`, `httpx`, sockets, or another network client directly.

Proposed interface:

```python
class SafeHttpClient:
    def request(
        self,
        *,
        scan_context,
        method,
        url,
        headers=None,
        max_response_bytes=None,
    ):
        ...
```

The gateway will enforce:

- Allowed schemes.
- URL normalization.
- Host validation.
- DNS resolution.
- IP classification.
- Port restrictions.
- Scope restrictions.
- Redirect validation.
- Timeout limits.
- Response-size limits.
- Request counting.
- Header restrictions.
- Cancellation checks.
- Safe error normalization.

---

## 10.3 Detector Interface

Every detector must implement a common interface.

Conceptual example:

```python
class Detector:
    detector_id: str
    version: str
    scan_type: str
    maximum_requests: int

    def execute(self, context, http_client):
        ...
```

Every detector must declare:

- Identifier.
- Version.
- Scan type.
- Required request methods.
- Maximum request count.
- Maximum execution time.
- Finding categories.
- Failure behavior.

---

## 10.4 Passive Detectors

Initial passive detector categories may include:

- Security headers.
- HTTPS behavior.
- TLS certificate metadata.
- Cookie security attributes.
- Redirect behavior.
- Exposed server metadata.
- Safe public-resource analysis.

The final detector list will be defined in a dedicated scanner specification.

---

## 10.5 Active Detectors

Active detectors will be stored separately from passive detectors.

They will remain disabled until security release gates pass.

Active detectors must require:

- Verified target.
- Explicit authorization.
- Approved profile.
- Frozen scope.
- Request budget.
- Detector safety approval.

---

## 10.6 Result Normalization

All detector outputs will be converted into a standard result format.

Conceptual structure:

```text
detector_id
detector_version
category
title
severity
confidence
validation_status
affected_location
description
impact
recommendation
safe_evidence
```

Detector exceptions must not automatically fail the entire scan.

---

# 11. Background Processing Architecture

## 11.1 Celery Responsibilities

Celery will process:

- Scan execution.
- Report generation.
- Verification tasks when asynchronous behavior is useful.
- Scheduled cleanup.
- Expired verification handling.
- Expired report cleanup.

---

## 11.2 Task Payloads

Task payloads should contain identifiers only.

Example:

```json
{
  "scan_id": "uuid",
  "task_id": "uuid"
}
```

The worker will reload current data from PostgreSQL.

---

## 11.3 Source of Truth

PostgreSQL is the authoritative source for:

- Scan status.
- Target status.
- Verification status.
- Cancellation state.
- Findings.
- Reports.
- Audit events.

Redis is not the permanent source of truth.

---

## 11.4 Task Idempotency

Tasks must tolerate duplicate delivery.

A scan worker must:

1. Acquire a scan execution lock.
2. Read the latest scan state.
3. Stop if the scan is already terminal.
4. Verify the task identifier.
5. Recheck target and account status.
6. Execute only once.
7. Finalize using a transaction.
8. Release the lock.

---

## 11.5 Celery Queues

Suggested queues:

```text
scans
reports
maintenance
notifications
```

Passive and active scans may later use separate queues.

---

## 11.6 Worker Isolation

Scanner workers and report workers may run in separate processes.

Benefits:

- Independent resource limits.
- Better failure isolation.
- Separate scaling.
- Safer permissions.
- More predictable queue behavior.

---

# 12. Scan State Machine

```mermaid
stateDiagram-v2
    [*] --> queued
    queued --> validating
    validating --> running
    validating --> failed
    validating --> cancelled

    running --> cancelling
    running --> completed
    running --> completed_with_warnings
    running --> failed

    cancelling --> cancelled
    cancelling --> completed_with_warnings

    queued --> cancelled
    queued --> expired

    completed --> [*]
    completed_with_warnings --> [*]
    failed --> [*]
    cancelled --> [*]
    expired --> [*]
```

---

## 12.1 Terminal States

Terminal states are:

```text
completed
completed_with_warnings
failed
cancelled
expired
```

A terminal scan must not return to a running state.

---

## 12.2 Status Ownership

Only approved application services and worker services may change scan status.

Normal API serializers must not allow users to write status values directly.

---

# 13. Target Verification Flow

```mermaid
sequenceDiagram
    participant User
    participant Frontend
    participant API
    participant Database
    participant Worker
    participant Target

    User->>Frontend: Add target
    Frontend->>API: POST target
    API->>API: Normalize and validate URL
    API->>Database: Save pending target
    Database-->>API: Target ID
    API-->>Frontend: Target created

    User->>Frontend: Select verification method
    Frontend->>API: Request verification token
    API->>Database: Save expiring token
    API-->>Frontend: Verification instructions

    User->>Target: Publish DNS/file/meta proof
    User->>Frontend: Verify now
    Frontend->>API: Start verification
    API->>Worker: Queue verification
    Worker->>Database: Load target and token
    Worker->>Target: Safe verification request
    Worker->>Database: Save result
    Frontend->>API: Poll status
    API-->>Frontend: Verified or failed
```

---

# 14. Passive Scan Flow

```mermaid
sequenceDiagram
    participant User
    participant Frontend
    participant API
    participant Database
    participant Redis
    participant Worker
    participant Target

    User->>Frontend: Start passive scan
    Frontend->>API: POST scan request
    API->>API: Check account, target, profile, limits
    API->>Database: Create queued scan and audit event
    API->>Redis: Submit task
    API-->>Frontend: Return scan ID

    Worker->>Redis: Receive task
    Worker->>Database: Lock and load scan
    Worker->>Database: Recheck target and authorization
    Worker->>Target: Safe limited requests
    Worker->>Database: Store events and findings
    Worker->>Database: Finalize scan

    Frontend->>API: Poll scan
    API->>Database: Read current state
    API-->>Frontend: Progress and results
```

---

# 15. Report Generation Flow

```mermaid
sequenceDiagram
    participant User
    participant Frontend
    participant API
    participant Database
    participant Redis
    participant Worker
    participant Storage

    User->>Frontend: Generate report
    Frontend->>API: POST report request
    API->>API: Verify scan ownership and status
    API->>Database: Create queued report version
    API->>Redis: Submit report task
    API-->>Frontend: Return report ID

    Worker->>Database: Load scan and findings
    Worker->>Worker: Escape and format content
    Worker->>Worker: Generate PDF
    Worker->>Storage: Upload private file
    Worker->>Database: Save checksum and status

    Frontend->>API: Request download
    API->>API: Verify authorization
    API-->>Frontend: Protected download response
```

---

# 16. Database Architecture

PostgreSQL will store relational application data.

Main entity groups:

```text
Identity
Targets and Verification
Scopes and Profiles
Scans and Events
Findings and Evidence
Reports
Audit Logs
```

The detailed schema will be defined in:

```text
docs/DATABASE_SCHEMA.md
```

---

## 16.1 Identifier Strategy

Public resources should use UUID identifiers.

Benefits:

- Reduced identifier guessing.
- Easier distributed generation.
- Safer external references.

UUIDs do not replace authorization checks.

---

## 16.2 Transactions

Transactions are required for operations such as:

- Creating a scan and audit event.
- Claiming a scan task.
- Finalizing scan statistics.
- Updating target verification.
- Creating a report version.
- Cancelling a scan.

---

## 16.3 Immutable Snapshots

Each scan should store a snapshot of:

- Target hostname.
- Normalized target URL.
- Verification state.
- Scope.
- Profile version.
- Detector versions.
- Request limits.
- Authorization confirmation.

This preserves historical accuracy if later configuration changes.

---

## 16.4 Database Indexing

Indexes will likely be required for:

- User email.
- Resource owner.
- Target hostname.
- Target status.
- Scan status.
- Scan creation date.
- Findings by severity.
- Findings by validation status.
- Reports by scan.
- Audit events by actor and date.

Final indexes will be defined with the schema.

---

# 17. Redis Architecture

Redis will support:

- Celery message brokering.
- Short-lived distributed locks.
- Rate-limit state.
- Short-lived cache values.
- Temporary coordination state.

Redis will not permanently store:

- Findings.
- Reports.
- Final scan status.
- Verification authority.
- Audit history.

---

# 18. Report Storage Architecture

Reports must use private storage.

Supported architectural options:

1. Private object storage.
2. Provider-managed private file storage.
3. Backend-served local storage for development only.

Production report files must not rely on temporary worker filesystems.

---

## 18.1 Storage Abstraction

The report module should use a storage interface.

Conceptual example:

```python
class ReportStorage:
    def save(self, file, storage_key):
        ...

    def open(self, storage_key):
        ...

    def delete(self, storage_key):
        ...

    def create_temporary_download(self, storage_key, expires_in):
        ...
```

This reduces provider lock-in.

---

# 19. API Architecture

The API base path will be:

```text
/api/v1/
```

The final endpoint contract will be defined in:

```text
docs/API_SPEC.md
```

---

## 19.1 API Conventions

The API will use:

- JSON request and response bodies.
- Versioned paths.
- UUID resource identifiers.
- Consistent error objects.
- Pagination.
- Approved filtering.
- Approved ordering.
- Request identifiers.
- Rate limiting.
- OpenAPI documentation.

---

## 19.2 Error Structure

Conceptual error format:

```json
{
  "error": {
    "code": "scan_not_allowed",
    "message": "This scan cannot be started.",
    "details": {},
    "request_id": "uuid"
  }
}
```

Sensitive internal details must not be returned.

---

## 19.3 API Ownership Filtering

Normal user querysets must be scoped by authenticated ownership before object lookup.

Conceptual pattern:

```python
Target.objects.filter(owner=request.user)
```

The application must not retrieve a global object and rely only on frontend behavior.

---

# 20. Caching Strategy

Caching will be conservative.

Possible cache candidates:

- Public configuration.
- Scan profile definitions.
- Dashboard summary calculations.
- Short-lived verification lookup results.
- Health information.

The following must not rely solely on cache:

- Authorization.
- Target status.
- Verification authority.
- Cancellation state.
- Scan final state.
- Report ownership.

---

# 21. Rate-Limiting Architecture

Rate limits will exist at multiple levels:

```text
Authentication endpoint
User account
Target
Scan profile
Worker queue
Global platform
```

Rate-limit decisions should combine:

- User identity.
- IP address where appropriate.
- Operation type.
- Resource identifier.
- Time window.

The database or Redis may store rate-limit state.

---

# 22. Audit Architecture

Audit events will be written through a centralized audit service.

Conceptual interface:

```python
audit.record(
    actor=user,
    action="scan.created",
    resource=scan,
    outcome="success",
    metadata=safe_metadata,
)
```

Audit writing should be part of the same transaction as critical state changes when practical.

---

# 23. Observability Architecture

The platform should produce:

- Structured application logs.
- Structured worker logs.
- Request identifiers.
- Task identifiers.
- Scan identifiers.
- Health checks.
- Error tracking.
- Queue metrics.
- Scan duration metrics.
- Failure-rate metrics.
- Security audit events.

---

## 23.1 Correlation Identifiers

Relevant operations should include:

```text
request_id
task_id
scan_id
user_id
target_id
```

Identifiers must be safe to log.

---

## 23.2 Health Endpoints

Suggested endpoints:

```text
/health/live/
/health/ready/
```

### Liveness

Confirms that the process is running.

### Readiness

Confirms required dependencies are available.

Detailed dependency errors must not be exposed publicly.

---

# 24. Failure Handling

## 24.1 API Failure

The API must:

- Return a safe standardized error.
- Include a request identifier.
- Avoid stack traces.
- Preserve database consistency.
- Log internal diagnostic details safely.

---

## 24.2 Target Failure

The scanner must handle:

- DNS failure.
- Connection timeout.
- TLS failure.
- Invalid response.
- Oversized response.
- Redirect outside scope.
- Target rate limiting.
- Partial detector failure.

A detector failure should normally produce:

```text
inconclusive
```

or:

```text
error
```

rather than a false security finding.

---

## 24.3 Redis Failure

If Redis is unavailable:

- New background tasks should fail safely.
- The API must not claim that a scan was queued successfully.
- Existing permanent state remains in PostgreSQL.
- A safe retry may be offered.

---

## 24.4 Worker Failure

If a worker terminates:

- The task may be redelivered.
- Idempotency must prevent duplicate finalization.
- Stale running scans must be detectable.
- Administrative recovery must be possible.
- Timeouts must mark scans appropriately.

---

## 24.5 Storage Failure

If report storage fails:

- Scan findings remain available.
- Report status becomes failed.
- A safe retry may be allowed.
- The scan itself must not be marked failed.

---

# 25. Deployment Architecture

The architecture must remain provider-neutral.

A possible production topology is:

```mermaid
flowchart TB
    INTERNET[Internet]

    CDN[Frontend Hosting / CDN]
    API[Django API Service]
    WORKER[Celery Scanner Worker]
    REPORTWORKER[Celery Report Worker]

    DB[(Managed PostgreSQL)]
    REDIS[(Managed Redis)]
    STORAGE[(Private Object Storage)]
    MONITORING[Monitoring and Error Tracking]

    INTERNET --> CDN
    INTERNET --> API

    CDN --> API

    API --> DB
    API --> REDIS
    API --> STORAGE

    REDIS --> WORKER
    REDIS --> REPORTWORKER

    WORKER --> DB
    WORKER --> INTERNET

    REPORTWORKER --> DB
    REPORTWORKER --> STORAGE

    API -. telemetry .-> MONITORING
    WORKER -. telemetry .-> MONITORING
    REPORTWORKER -. telemetry .-> MONITORING
```

---

## 25.1 Deployment Units

Suggested deployment units:

1. Frontend application.
2. Django API service.
3. Scanner worker.
4. Report worker.
5. PostgreSQL.
6. Redis.
7. Private file storage.

---

## 25.2 Development Environment

Local development should use Docker Compose for:

- PostgreSQL.
- Redis.

The backend and frontend may initially run directly on the developer machine for faster iteration.

A later configuration may containerize all services.

---

## 25.3 Environment Separation

Separate environments:

```text
local
test
staging
production
```

Each environment must use separate:

- Database.
- Redis.
- Storage.
- Credentials.
- Monitoring configuration.
- Email configuration.

---

# 26. Security Architecture

Security controls are distributed across layers.

## Frontend

- Safe rendering.
- No long-lived secret storage.
- Secure authentication handling.
- Form validation.
- Accessible warnings.

## API

- Authentication.
- Authorization.
- Ownership filtering.
- Rate limiting.
- Input validation.
- CSRF and CORS controls.
- Audit logging.

## Database

- Constraints.
- Transactions.
- Least-privilege credentials.
- Private networking.

## Worker

- Task state validation.
- Resource limits.
- Timeouts.
- Cancellation.
- Idempotency.

## Scanner Transport

- SSRF protection.
- Scope enforcement.
- DNS validation.
- Redirect validation.
- Response limits.
- Port restrictions.

## Storage

- Private reports.
- Authorized downloads.
- Short-lived signed links.
- Checksums.

---

# 27. Scalability Strategy

Initial scalability will focus on worker scaling.

The API and scanner worker can scale independently.

---

## 27.1 Horizontal API Scaling

Multiple API instances may share:

- PostgreSQL.
- Redis.
- Private storage.

API instances must remain stateless where practical.

---

## 27.2 Horizontal Worker Scaling

Additional worker instances may consume from scanner queues.

Concurrency must still respect:

- Per-user limits.
- Per-target limits.
- Global limits.
- Scan execution locks.

---

## 27.3 Database Scaling

Initial strategy:

- Appropriate indexes.
- Pagination.
- Efficient queries.
- Limited evidence storage.
- Retention policies.

Read replicas and partitioning are future considerations.

---

## 27.4 Storage Scaling

Reports and large artifacts should remain outside PostgreSQL.

PostgreSQL should store metadata and references.

---

# 28. Testing Architecture

## 28.1 Unit Tests

Unit tests will cover:

- Domain policies.
- URL normalization.
- IP classification.
- Scope rules.
- State transitions.
- Finding normalization.
- Redaction.
- Report formatting.

---

## 28.2 Integration Tests

Integration tests will cover:

- API and PostgreSQL.
- Celery task behavior.
- Redis locks.
- Storage abstraction.
- Authentication lifecycle.
- Resource ownership.

---

## 28.3 Scanner Tests

Scanner tests must use:

- Mock HTTP transports.
- Controlled test servers.
- Local intentionally vulnerable targets when approved.
- No arbitrary public targets.

---

## 28.4 End-to-End Tests

End-to-end tests will cover:

```text
Register
Login
Create target
Verify target
Start passive scan
View progress
View findings
Generate report
Download report
```

---

## 28.5 Architecture Enforcement

Possible architecture tests may ensure:

- Detectors do not import direct HTTP clients.
- API views do not execute scanners.
- Normal users cannot query global resources.
- Reports are not stored in public locations.
- Active detectors remain disabled by default.

---

# 29. Repository-Level Structure

Proposed final structure:

```text
authorized-web-security-scanner/
├── PROJECT_CHARTER.md
├── README.md
├── AGENTS.md
├── .gitignore
├── .env.example
├── docker-compose.yml
│
├── docs/
│   ├── REQUIREMENTS.md
│   ├── SECURITY_MODEL.md
│   ├── ARCHITECTURE.md
│   ├── DATABASE_SCHEMA.md
│   ├── API_SPEC.md
│   ├── TEST_STRATEGY.md
│   ├── EXTERNAL_SERVICES.md
│   ├── IMPLEMENTATION_PLAN.md
│   └── decisions/
│
├── backend/
├── frontend/
├── scripts/
└── .github/
    └── workflows/
```

Files not yet created are planned and should not be added prematurely.

---

# 30. Architecture Decisions

The following decisions are accepted for the initial architecture:

1. Use a modular monolith.
2. Use separate asynchronous workers.
3. Use React and TypeScript for the frontend.
4. Use Django and Django REST Framework for the backend.
5. Use PostgreSQL as the authoritative database.
6. Use Redis for Celery and short-lived coordination.
7. Use Celery for scan and report tasks.
8. Use UUIDs for public resource identifiers.
9. Use polling for initial scan progress.
10. Use private report storage.
11. Centralize all scanner network requests.
12. Prevent detectors from creating direct network clients.
13. Implement passive scanning before active scanning.
14. Use feature-based frontend organization.
15. Use domain-based backend modules.
16. Keep API views thin.
17. Store immutable scan configuration snapshots.
18. Use structured logging and correlation identifiers.
19. Keep deployment provider-neutral.
20. Do not use microservices in the first release.

---

# 31. Pending Architecture Decisions

The following remain open:

1. Final Python and Django versions.
2. Final React and package versions.
3. Exact authentication package.
4. Exact refresh-token implementation.
5. Final CSRF strategy.
6. Exact HTTP client library.
7. Exact DNS resolver implementation.
8. Exact distributed-lock implementation.
9. Exact PDF library.
10. Exact report storage provider.
11. Exact email provider.
12. Exact monitoring provider.
13. Exact hosting providers.
14. Exact rate-limit package.
15. Exact task-result backend.
16. Whether staging is always deployed.
17. Whether report generation receives a separate worker immediately.
18. Whether Server-Sent Events are added after polling.
19. Exact data-retention periods.
20. Exact active-detector architecture.
21. Codex, ChatGPT, Claude, and other AI coding agents are development tools only and are not runtime dependencies of the production application.
22. Scanner detectors and target-verification implementations must not create outbound network clients directly. All target-facing network requests must pass through the centralized Safe Transport Gateway.

These decisions will be recorded in Architecture Decision Records.

---

# 32. Architecture Decision Records

Major technical decisions will be stored in:

```text
docs/decisions/
```

Naming pattern:

```text
0001-modular-monolith.md
0002-authentication-strategy.md
0003-safe-http-client.md
```

Each record should contain:

- Context.
- Decision.
- Alternatives considered.
- Consequences.
- Security impact.
- Status.

---

# 33. Acceptance Criteria

This architecture document is accepted when:

- The architectural style is defined.
- Main components are identified.
- Frontend responsibilities are defined.
- Backend responsibilities are defined.
- Module boundaries are defined.
- Scanner components are defined.
- The safe transport gateway is mandatory.
- Background processing is defined.
- Data ownership is defined.
- Scan state transitions are defined.
- Main workflows are documented.
- Failure handling is documented.
- Deployment topology is documented.
- Scalability strategy is documented.
- Testing boundaries are documented.
- Security controls are mapped to architectural layers.
- Accepted and pending decisions are recorded.

---

# 34. Next Document

The next planning document will be:

```text
docs/DATABASE_SCHEMA.md
```

It will define:

- Tables.
- Fields.
- Data types.
- Relationships.
- Constraints.
- Indexes.
- State values.
- Immutable snapshots.
- Deletion behavior.
- Retention behavior.
- Audit relationships.


